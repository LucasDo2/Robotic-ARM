#include "controller.hpp"

namespace arm {
bool Config::valid() const {
    if (!simulation || !watchdogMs || watchdogMs>1000 || !homeMs || homeMs>60000 ||
        !segmentMs || segmentMs>60000 || !gripMs || gripMs>10000 || !tripMa || tripMa>10000)
        return false;
    for (const auto& a:axis)
        if (a.low>=0 || a.high<=0 || a.low < -10000000 || a.high>10000000 ||
            a.jogMax<=0 || a.segmentMax<a.jogMax || a.segmentMax>a.high-a.low ||
            a.searchMax<=0 || a.searchMax>a.high-a.low ||
            (a.seekSign!=1 && a.seekSign!=-1) || !a.intervalMs || a.intervalMs>1000)
            return false;
    return true;
}

bool Controller::trip(Fault why) {
    mask=0;
    s=State::Fault;
    reason=why;
    if (!d.write(Frame{})) reason=Fault::Driver;
    return false;
}
void Controller::stop() {
    mask=0;
    if (s!=State::Fault) s=State::Disabled;
    if (!d.write(Frame{})) trip(Fault::Driver);
}
bool Controller::send(const Frame& f) {
    return d.write(f) || trip(Fault::Driver);
}
bool Controller::check(uint32_t now) {
    if (s==State::Disabled || s==State::Fault) return false;
    if (now-beat>=c.watchdogMs) return trip(Fault::Watchdog);
    in=d.sample();
    if (!in.valid || in.currentMa<0) return trip(Fault::Input);
    if (!in.stopOk) return trip(Fault::Stop);
    if (!in.holdPermit) return trip(Fault::Permission);
    if (!in.brakeOk) return trip(Fault::Brake);
    if (uint32_t(in.currentMa)>=c.tripMa) return trip(Fault::Current);
    for (unsigned i=0;i<N;i++) {
        if (in.alarm[i]) return trip(Fault::Alarm);
        if (in.low[i] || in.high[i]) return trip(Fault::Limit);
    }
    return true;
}
bool Controller::manualRearm(uint32_t now) {
    if (s!=State::Disabled && s!=State::Fault) return false;
    if (!c.valid()) return trip(Fault::Config);
    mask=0;
    beat=last=now;
    s=State::Idle;
    reason=Fault::None;
    return check(now) && send(Frame{});
}
bool Controller::heartbeat(uint32_t now) {
    if (!check(now)) return false; // Late heartbeats cannot revive a session.
    beat=now;
    return true;
}
bool Controller::home(unsigned axis,uint32_t now) {
    if (!check(now) || s!=State::Idle || axis>=N) return false;
    channel=axis;
    mask &= ~(1u<<axis);
    searched=0;
    start=now;
    s=in.home[axis]?State::Clear:State::Seek;
    return true;
}
void Controller::homeTick(uint32_t now) {
    if (now-start>=c.homeMs) { trip(Fault::HomeTimeout); return; }
    const Axis& a=c.axis[channel];
    if (now-last<a.intervalMs) return;
    const bool hit=in.home[channel];
    if (s==State::Clear && !hit) s=State::Seek;
    else if (s==State::Seek && hit) s=State::Backoff;
    else if (s==State::Backoff && !hit) s=State::Latch;
    else if (s==State::Latch && hit) {
        pos[channel]=0;
        mask |= 1u<<channel;
        s=State::Idle;
        send(Frame{});
        return;
    }
    if (searched>=a.searchMax) { trip(Fault::Search); return; }
    Frame f;
    f.step[channel]=(s==State::Seek || s==State::Latch)?a.seekSign:-a.seekSign;
    ++searched;
    last=now;
    send(f);
}
bool Controller::jog(unsigned axis,int32_t delta,uint32_t now) {
    if (axis>=N || !c.valid()) return false;
    const Axis& a=c.axis[axis];
    if (!delta || delta>a.jogMax || delta < -a.jogMax) return false;
    Pose target=pos;
    target[axis]+=delta;
    return trajectory(target,a.intervalMs,now);
}
bool Controller::trajectory(const Pose& target,uint32_t periodMs,uint32_t now) {
    if (!check(now) || s!=State::Idle || !referenced() || !periodMs) return false;
    int32_t longest=0;
    Pose span{};
    for (unsigned i=0;i<N;i++) {
        const Axis& a=c.axis[i];
        if (target[i]<a.low || target[i]>a.high) return false;
        int32_t diff=target[i]-pos[i];
        span[i]=diff<0?-diff:diff;
        if (span[i]>a.segmentMax || (span[i] && periodMs<a.intervalMs)) return false;
        if (span[i]>longest) longest=span[i];
    }
    if (!longest || uint64_t(longest)*periodMs>c.segmentMs) return false;
    length=remaining=longest;
    goal=target;
    error=Pose{};
    distance=span;
    start=last=now;
    period=periodMs;
    s=State::Move;
    return true;
}
bool Controller::grip(int direction,uint32_t durationMs,uint32_t now) {
    if (!check(now) || s!=State::Idle || !referenced() || (direction!=1 && direction!=-1)
        || !durationMs || durationMs>=c.gripMs) return false;
    start=now;
    period=durationMs;
    roller=direction;
    s=State::Grip;
    Frame f;
    f.roller=roller;
    return send(f);
}
void Controller::tick(uint32_t now) {
    if (!check(now)) return;
    Frame f;
    switch (s) {
    case State::Grip:
        if (now-start>=c.gripMs) { trip(Fault::GripTimeout); return; }
        if (now-start>=period) s=State::Idle;
        else f.roller=roller;
        send(f);
        break;
    case State::Move:
        if (now-start>c.segmentMs) { trip(Fault::MotionTimeout); return; }
        if (now-last<period) return;
        last=now; // No catch-up bursts after scheduler delays.
        for (unsigned i=0;i<N;i++) {
            error[i]+=distance[i];
            if (error[i]>=length) {
                error[i]-=length;
                f.step[i]=goal[i]>pos[i]?1:-1;
            }
        }
        if (!send(f)) return;
        for (unsigned i=0;i<N;i++) pos[i]+=f.step[i];
        if (--remaining==0) { s=State::Idle; send(Frame{}); }
        break;
    case State::Clear: case State::Seek: case State::Backoff: case State::Latch:
        homeTick(now);
        break;
    default: break;
    }
}
}
