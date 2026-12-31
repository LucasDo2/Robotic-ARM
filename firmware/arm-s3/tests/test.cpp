#include "controller.hpp"
#include <stdio.h>
#include <stdlib.h>
using namespace arm;
static int checks;
#define CHECK(x) do { ++checks; if (!(x)) { printf("FAIL line %d: %s\n",__LINE__,#x); exit(1); } } while(0)

Config fixture() {
    Config c;
    c.simulation=true;
    c.watchdogMs=100; c.homeMs=30; c.segmentMs=40; c.gripMs=20; c.tripMa=300;
    for (auto& a:c.axis) {
        a.low=-10; a.high=10; a.jogMax=3; a.segmentMax=10; a.searchMax=8;
        a.seekSign=-1; a.intervalMs=2;
    }
    return c;
}
struct Rig {
    MockDriver d;
    Controller ctl;
    uint32_t t=0;
    Rig(Config c=fixture()):ctl(c,d) {
        d.in.valid=d.in.stopOk=d.in.holdPermit=d.in.brakeOk=true;
        d.in.currentMa=0;
    }
    void step(uint32_t ms=2) { t+=ms; ctl.tick(t); }
    void ready() {
        CHECK(ctl.manualRearm(t));
        for (unsigned i=0;i<N;i++) {
            CHECK(ctl.home(i,t));
            step(); CHECK(d.last.step[i]==-1);
            d.in.home[i]=true; step(); CHECK(d.last.step[i]==1);
            d.in.home[i]=false; step(); CHECK(d.last.step[i]==-1);
            d.in.home[i]=true; step(); CHECK(ctl.state()==State::Idle);
            d.in.home[i]=false;
        }
        CHECK(ctl.referenced());
    }
    void fault(Fault why) {
        CHECK(ctl.state()==State::Fault && ctl.fault()==why);
        CHECK(!ctl.referenced() && !d.last.roller && d.last.step==Pose{});
    }
};
void configTests() {
    Rig r(Config{});
    r.step(); CHECK(r.ctl.state()==State::Disabled && !r.d.pulses);
    CHECK(!r.ctl.manualRearm(0)); r.fault(Fault::Config);
    Config c=fixture(); CHECK(c.valid());
    c.axis[5].intervalMs=0; CHECK(!c.valid());
    c=fixture(); c.axis[2].low=INT32_MIN; CHECK(!c.valid());
    c=fixture(); c.axis[0].seekSign=0; CHECK(!c.valid());
    c=fixture(); c.tripMa=0; CHECK(!c.valid());
}
void homingTests() {
    Rig r;
    CHECK(!r.ctl.home(0,0)); CHECK(r.ctl.manualRearm(0));
    CHECK(!r.ctl.jog(1,1,0) && !r.ctl.grip(1,2,0) && !r.ctl.home(6,0));
    r.d.in.home[1]=true;
    CHECK(r.ctl.home(1,0)); r.step(); CHECK(r.d.last.step[1]==1);
    for(int i=0;i<8;i++) r.step();
    r.fault(Fault::Search);
    CHECK(r.ctl.manualRearm(r.t)); CHECK(r.ctl.home(2,r.t));
    r.step(30); r.fault(Fault::HomeTimeout);
}
void motionTests() {
    Rig r; r.ready();
    CHECK(!r.ctl.jog(0,INT32_MIN,r.t) && !r.ctl.jog(6,1,r.t));
    Pose p={{10,-4,2,0,1,-9}};
    CHECK(!r.ctl.trajectory(p,1,r.t) && !r.ctl.trajectory(p,UINT32_MAX,r.t));
    CHECK(r.ctl.trajectory(p,2,r.t));
    CHECK(!r.ctl.home(0,r.t) && !r.ctl.grip(1,10,r.t));
    r.step(1); CHECK(r.ctl.position()==Pose{});
    r.step(1); CHECK(r.ctl.position()[0]==1 && r.ctl.position()[1]==0);
    for(int i=1;i<10;i++) r.step();
    CHECK(r.ctl.position()==p && r.ctl.state()==State::Idle);
    CHECK(!r.ctl.jog(0,1,r.t));
    CHECK(r.ctl.heartbeat(r.t)); CHECK(r.ctl.jog(0,-3,r.t)); r.step(10); CHECK(r.ctl.position()[0]==9);
    r.step(31); r.fault(Fault::MotionTimeout);
}
void interlocks() {
    const Fault cases[]={Fault::Stop,Fault::Permission,Fault::Brake,Fault::Alarm,
        Fault::Limit,Fault::Limit,Fault::Input,Fault::Input,Fault::Driver};
    for(unsigned i=0;i<9;i++) {
        Rig r; r.ready(); CHECK(r.ctl.jog(2,3,r.t));
        auto& in=r.d.in;
        Inputs clean=in;
        switch(i) {
            case 0: in.stopOk=false; break;
            case 1: in.holdPermit=false; break;
            case 2: in.brakeOk=false; break;
            case 3: in.alarm[4]=true; break;
            case 4: in.low[0]=true; break;
            case 5: in.high[5]=true; break;
            case 6: in.valid=false; break;
            case 7: in.currentMa=-1; break;
            case 8: r.d.fail=true; break;
        }
        auto count=r.d.pulses;
        r.step(); r.fault(cases[i]);
        CHECK(!r.ctl.manualRearm(r.t));
        in=clean; r.d.fail=false; r.step();
        CHECK(!r.ctl.heartbeat(r.t) && r.d.pulses==count);
        CHECK(r.ctl.manualRearm(r.t) && !r.ctl.jog(0,1,r.t));
        r.ctl.stop(); CHECK(r.ctl.state()==State::Disabled);
    }
}
void watchdog() {
    Rig r; r.t=UINT32_MAX-10; CHECK(r.ctl.manualRearm(r.t));
    r.step(99); CHECK(r.ctl.heartbeat(r.t));
    CHECK(!r.ctl.heartbeat(r.t+100)); r.fault(Fault::Watchdog);
    Rig b; b.ready(); CHECK(b.ctl.grip(1,10,b.t)); b.step(100); b.fault(Fault::Watchdog);
}
void rollers() {
    Rig r; r.ready();
    CHECK(!r.ctl.grip(0,1,r.t) && !r.ctl.grip(1,20,r.t));
    CHECK(r.ctl.grip(-1,8,r.t) && r.d.last.roller==-1);
    r.step(8); CHECK(!r.d.last.roller && r.ctl.state()==State::Idle);
    CHECK(r.ctl.grip(1,8,r.t)); r.d.in.currentMa=300; r.step(); r.fault(Fault::Current);
    Rig q; q.ready(); CHECK(q.ctl.grip(1,8,q.t)); q.step(20); q.fault(Fault::GripTimeout);
}
int main() {
    configTests(); homingTests(); motionTests(); interlocks(); watchdog(); rollers();
    printf("PASS: 6 groups, %d checks\n",checks);
}

