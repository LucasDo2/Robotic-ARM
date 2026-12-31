#include "planner.hpp"
#include <algorithm>
#include <limits>

namespace arm {
Result Planner::lock(Status reason) {
    state_ = State::locked;
    pending_.clear();
    dir_ = {};
    step_ = {};
    fall_ = {};
    return {reason, state_, {}};
}

Result Planner::update(Time now, const Frame& cmd, Inputs in, bool rearm) {
    // Keep the clock high-water mark across faults and rearm attempts.
    if (now < last_) return lock(Status::regression);
    last_ = now;
    if (in.stop || in.hold || !in.rail_ok || !in.permit)
        return lock(Status::inhibited);
    for (auto v : cmd)
        if (v < -1 || v > 1) return lock(Status::invalid_frame);

    constexpr Time limit = std::numeric_limits<Time>::max();
    constexpr Time span = setup_us + high_us;
    const bool moving = cmd != Frame{};
    if (rearm) {
        if (moving) return lock(Status::zero_required);
        if (now > limit - guard_us) return lock(Status::time_overflow);
        lock(Status::ok);
        start_ = now;
        state_ = State::guarding;
        return {Status::ok, state_, {}};
    }
    if (state_ == State::locked) return lock(Status::locked);
    if (state_ == State::guarding) {
        if (moving) return lock(Status::zero_required);
        if (now - start_ >= guard_us) state_ = State::armed;
        return {Status::ok, state_, {}};
    }

    // Every requested axis rises at now+10, even with unchanged direction.
    // Validate the whole frame before releasing or scheduling any edges.
    if (moving && now > limit - span) return lock(Status::time_overflow);
    for (std::size_t i = 0; i < cmd.size(); ++i) {
        if (!cmd[i] || !fall_[i]) continue;
        const Time rise = now + setup_us;
        const Time f = fall_[i];
        if (rise < f || rise - f < low_us || rise - (f - high_us) < period_us)
            return lock(Status::too_fast);
        // Conservative hold measured from the previous falling edge.
        if ((cmd[i] > 0) != bool(dir_[i]) && (now < f || now - f < hold_us))
            return lock(Status::too_fast);
    }

    Result out{Status::ok, state_, {}};
    auto first_future = pending_.begin();
    while (first_future != pending_.end() && first_future->at <= now) {
        step_[first_future->axis] = first_future->high;
        out.due.push_back(*first_future++);
    }
    pending_.erase(pending_.begin(), first_future);
    for (std::size_t i = 0; i < cmd.size(); ++i) {
        if (!cmd[i]) continue;
        const bool positive = cmd[i] > 0;
        if (positive != bool(dir_[i])) {
            dir_[i] = positive;
            out.due.push_back({now, i, Line::direction, positive});
        }
        fall_[i] = now + span;
        pending_.push_back({now + setup_us, i, Line::step, true});
        pending_.push_back({fall_[i], i, Line::step, false});
    }
    std::sort(pending_.begin(), pending_.end(), [](const Edge& a, const Edge& b) {
        return a.at == b.at ? a.axis < b.axis : a.at < b.at;
    });
    return out;
}
} // namespace arm
