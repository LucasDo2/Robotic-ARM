"""Offline single-attempt trace classifier. No controller or device interface."""
from dataclasses import dataclass
from field_inputs import Observer, Read, MASK

AGE, SKEW, STABLE, BUDGET = 5, 1, 2, 40  # synthetic ticks and samples


@dataclass(frozen=True)
class Config:
    epoch: int
    verified: bool
    bank: int
    seqop: int
    iodir: bytes
    ipol: bytes


@dataclass(frozen=True)
class Datum:
    axis: int
    epoch: int
    acquisition: int
    tick: int
    independent: bool
    qualified: bool
    at_mark: bool


@dataclass(frozen=True)
class Sample:
    now: int
    u1: Read
    u2: Read
    configs: tuple[Config, Config]
    datum: Datum | None = None
    acknowledge: bool = False


class Attempt:
    def __init__(self, axis, epoch):
        if type(axis) is not int or not 1 <= axis <= 6 or type(epoch) is not int or epoch < 0:
            raise ValueError("axis or session epoch")
        self.axis, self.epoch = axis, epoch
        self.bit = 1 << (axis - 1)
        self.observer = Observer(max_age=AGE, samples=STABLE)
        self.state = "baseline"
        self.reason = None
        self.start = self.last = None
        self.report = None
        self.dwell = self.edge = 0

    @property
    def referenced(self):
        return self.state == "corroborated"

    def reject(self, reason):
        self.state, self.reason = "rejected", reason

    def poll(self, now):
        if self.reason:
            return
        if type(now) is not int or not 0 <= now <= MASK or (
                self.last is not None and now < self.last):
            return self.reject("clock")
        self.last = now
        if self.observer.poll(now).reason == "stale":
            return self.reject("stale")
        if self.start is not None and now - self.start >= BUDGET:
            return self.reject("expired attempt")

    def observe(self, s):
        self.poll(s.now)
        if self.reason:
            return
        if self.start is None:
            self.start = s.now
        expected = Config(self.epoch, True, 0, 0, b"\xff\xff", bytes(2))
        if s.configs != (expected, expected) or any(
                c.verified is not True or type(c.epoch) is not int for c in s.configs):
            return self.reject("configuration or reset")
        r = self.report = self.observer.acquire(s.now, s.u1, s.u2)
        if r.rail_present is not True:
            return self.reject(r.reason)
        if not 0 <= s.u1.tick <= s.u2.tick <= s.now or s.u2.tick - s.u1.tick > SKEW:
            return self.reject("skew or wrap")
        if r.minimum or r.maximum:
            return self.reject("limit")
        if r.home & ~self.bit:
            return self.reject("other HOME")
        hit = bool(r.home)
        if self.state == "baseline":
            if hit:
                return self.reject("startup open")
            if s.acknowledge is True:
                self.report = self.observer.acknowledge(s.now)
                if self.report.valid:
                    self.state = "seek"
            return
        if self.state == "corroborated":
            return self.reject("trace complete")

        # Each phase must show its prior level twice before any transition.
        changing = hit == (self.state != "backoff")
        if changing and self.dwell < STABLE:
            return self.reject("early edge")
        if not changing and self.edge:
            return self.reject("chatter")
        if self.state == "latch":
            d = s.datum
            if (not isinstance(d, Datum) or d.independent is not True or
                    d.qualified is not True or d.at_mark is not hit or
                    any(type(v) is not int for v in (d.axis, d.epoch, d.acquisition, d.tick)) or
                    (d.axis, d.epoch, d.acquisition) != (self.axis, self.epoch, s.u1.acquisition)
                    or not s.u1.tick <= d.tick <= s.u2.tick):
                return self.reject("datum")
        if not changing:
            self.dwell += 1
            return
        self.edge += 1
        if self.edge == STABLE:
            self.state = {"seek": "backoff", "backoff": "latch",
                          "latch": "corroborated"}[self.state]
            self.dwell = self.edge = 0
