#pragma once
#include <array>
#include <cstddef>
#include <cstdint>
#include <vector>

namespace arm {
using Time = std::uint64_t;
using Frame = std::array<std::int32_t, 6>;

struct Inputs {
    bool stop = false;       // true inhibits
    bool hold = false;       // true inhibits, no automatic resume
    bool rail_ok = false;
    bool permit = false;     // independent external authorization
};
enum class State { locked, guarding, armed };
enum class Status { ok, locked, inhibited, regression, invalid_frame,
                    zero_required, too_fast, time_overflow };
enum class Line { direction, step };
struct Edge {
    Time at;
    std::size_t axis;        // 0..5
    Line line;
    bool high;               // direction high means positive
};
struct Result {
    Status status;
    State state;
    std::vector<Edge> due;   // chronological simulation history only
};

class Planner {
public:
    static constexpr Time high_us = 10, low_us = 10, setup_us = 10,
                          hold_us = 10, period_us = 20, guard_us = 250000;

    // Supply sampled inputs every call. Zero polls time without requesting steps.
    // A manual request restarts the guard. A later zero sample admits motion.
    Result update(Time now, const Frame& command, Inputs inputs,
                  bool manual_rearm = false);
    State state() const { return state_; }
    std::size_t pending() const { return pending_.size(); }
    // Logical levels after the last sample. Lock resets all levels immediately.
    Frame directions() const { return dir_; }
    Frame steps() const { return step_; }

private:
    Result lock(Status reason);
    State state_ = State::locked;
    Time last_ = 0, start_ = 0;
    Frame dir_{}, step_{};
    std::array<Time, 6> fall_{};
    std::vector<Edge> pending_;
};
} // namespace arm
