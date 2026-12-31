#pragma once
#include <stdint.h>
#include <array>

namespace arm {
constexpr unsigned N = 6;
using Pose = std::array<int32_t,N>;
struct Axis {
    int32_t low=0, high=0, jogMax=0, segmentMax=0, searchMax=0;
    int seekSign=0;
    uint32_t intervalMs=0;
};
struct Config {
    Axis axis[N]{};
    uint32_t watchdogMs=0, homeMs=0, segmentMs=0, gripMs=0, tripMa=0;
    bool simulation=false;
    bool valid() const;
};

// Unresolved physical integration record. Never interpreted as a pin map.
struct HardwareDraft {
    struct Path {
        int step=-1, dir=-1, enable=-1, alarm=-1, home=-1, minSwitch=-1, maxSwitch=-1;
        double reduction=0;
        int pulsesPerRev=0, polarity=0, phaseMa=0;
    } paths[N];
    double wrist[2][2]{};
    int stopOk=-1, holdPermit=-1, brakeFeedback=-1, rollerA=-1, rollerB=-1, currentSense=-1;
};

struct Inputs {
    bool valid=false, stopOk=false, holdPermit=false, brakeOk=false;
    bool alarm[N]{}, low[N]{}, high[N]{}, home[N]{};
    int32_t currentMa=-1;
};
struct Frame {
    // One signed pulse per path at most. A zero frame cancels all requests.
    Pose step{};
    int roller=0;
};
struct Driver {
    virtual Inputs sample()=0;
    virtual bool write(const Frame&)=0;
    virtual ~Driver()=default;
};
struct MockDriver final : Driver {
    Inputs in{};
    Frame last{};
    Pose net{};
    uint32_t pulses=0;
    bool fail=false;
    Inputs sample() override { return in; }
    bool write(const Frame& f) override {
        last=Frame{};
        if (fail) return false;
        last=f;
        for (unsigned i=0;i<N;i++) {
            net[i]+=f.step[i];
            if (f.step[i]) ++pulses;
        }
        return true;
    }
};
enum class State { Disabled, Fault, Idle, Clear, Seek, Backoff, Latch, Move, Grip };
enum class Fault { None, Config, Input, Stop, Permission, Brake, Alarm, Limit,
                   Current, Watchdog, HomeTimeout, Search, MotionTimeout, GripTimeout, Driver };

class Controller {
public:
    Controller(const Config& cfg, Driver& io): c(cfg), d(io) {}
    State state() const { return s; }
    Fault fault() const { return reason; }
    Pose position() const { return pos; }
    bool referenced() const { return mask==63; }
    void stop();
    bool manualRearm(uint32_t now);
    bool heartbeat(uint32_t now);
    bool home(unsigned axis,uint32_t now);
    bool jog(unsigned axis,int32_t delta,uint32_t now);
    bool trajectory(const Pose& target,uint32_t periodMs,uint32_t now);
    bool grip(int direction,uint32_t durationMs,uint32_t now);
    void tick(uint32_t now);
private:
    const Config c;
    Driver& d;
    State s=State::Disabled;
    Fault reason=Fault::None;
    Inputs in{};
    Pose pos{}, goal{}, error{}, distance{};
    unsigned mask=0, channel=0;
    int roller=0;
    int32_t remaining=0, length=0, searched=0;
    uint32_t beat=0, start=0, last=0, period=0;
    bool trip(Fault why);
    bool check(uint32_t now);
    bool send(const Frame& f);
    void homeTick(uint32_t now);
};
}
