"""Pure host observer. No hardware or motion interface."""
from dataclasses import dataclass, replace
from enum import Enum, auto

MASK = 0xFFFFFFFF
HALF = 1 << 31


class Bus(Enum):
    FIELD = auto()
    ANGLE = auto()


class Status(Enum):
    OK = auto()
    NACK = auto()
    TIMEOUT = auto()
    PARTIAL = auto()


@dataclass(frozen=True)
class Read:
    bus: Bus
    address: int
    acquisition: int
    tick: int
    status: Status
    data: bytes  # GPA, GPB


@dataclass(frozen=True)
class Report:
    reason: str = "startup"
    diagnostic_requested: bool = True
    clean_count: int = 0
    # Each mask uses bit zero for axis 1. None means unavailable.
    home: int | None = None
    minimum: int | None = None
    maximum: int | None = None
    rail_present: bool | None = None
    home_stable_mask: int = 0

    @property
    def valid(self):
        return self.reason == "qualified" and not self.diagnostic_requested


def _elapsed(new, old):
    return (new - old) & MASK


def _tick(t):
    return type(t) is int and 0 <= t <= MASK


def _decode(a, b):
    triples = (a[0], a[0] >> 3, a[1], b[0], b[0] >> 3, b[1])
    return tuple(sum(((v >> k) & 1) << i for i, v in enumerate(triples))
                 for k in range(3))


class Observer:
    def __init__(self, *, max_age, samples):
        if not _tick(max_age) or max_age == 0 or max_age >= HALF:
            raise ValueError("max_age must be 1..2^31-1")
        if type(samples) is not int or not 2 <= samples <= 65535:
            raise ValueError("samples must be 2..65535")
        self._age, self._n = max_age, samples
        self._now = self._oldest = self._last_end = None
        self._id = -1
        self._report = Report()
        self._runs = [0] * 6

    def _fail(self, reason):
        self._oldest = None
        self._runs = [0] * 6
        self._report = Report(reason)
        return self._report

    def poll(self, now):
        """Advance time without counting a sample."""
        if not _tick(now) or (self._now is not None and
                              _elapsed(now, self._now) >= HALF):
            return self._fail("clock")
        self._now = now
        if self._oldest is not None and _elapsed(now, self._oldest) > self._age:
            return self._fail("stale")
        return self._report

    def acknowledge(self, now):
        """One manual event. Early events are discarded."""
        current = self.poll(now)
        if current.reason == "awaiting acknowledgement":
            self._report = replace(current, reason="qualified",
                                   diagnostic_requested=False)
        return self._report

    def acquire(self, now, u1, u2, *, diagnostic_fault=False):
        """Submit exactly one attempted pair. Failed attempts consume IDs too."""
        previous = self._id
        reads = (u1, u2)
        for r in reads:
            if isinstance(r, Read) and type(r.acquisition) is int:
                self._id = max(self._id, r.acquisition)
        prior = self.poll(now)  # expiry between calls breaks continuity
        if not _tick(now) or self._now != now:
            return prior
        if diagnostic_fault is not False:
            return self._fail("diagnostic input")
        for address, r in enumerate(reads, 0x20):
            if not isinstance(r, Read):
                return self._fail("partial")
            if r.bus is not Bus.FIELD or type(r.address) is not int or r.address != address:
                return self._fail("source")
            if r.status is not Status.OK:
                return self._fail(r.status.name if isinstance(r.status, Status) else "status")
            if type(r.data) is not bytes or len(r.data) != 2:
                return self._fail("length")
            if type(r.acquisition) is not int or r.acquisition <= previous:
                return self._fail("replay")
            if not _tick(r.tick) or _elapsed(now, r.tick) > self._age:
                return self._fail("stale or future")
        if u1.acquisition != u2.acquisition:
            return self._fail("mixed acquisition")
        if (_elapsed(u2.tick, u1.tick) >= HALF or
                (self._last_end is not None and
                 not 0 < _elapsed(u1.tick, self._last_end) < HALF)):
            return self._fail("capture order")
        self._oldest, self._last_end = u1.tick, u2.tick
        home, minimum, maximum = _decode(u1.data, u2.data)
        if u2.data[1] & 8:
            self._fail("rail")
            self._report = replace(self._report, rail_present=False)
            return self._report

        stable = 0
        for i in range(6):
            bit = 1 << i
            if prior.home is None or (home ^ prior.home) & bit:
                self._runs[i] = 1
            else:
                self._runs[i] = min(self._n, self._runs[i] + 1)
            if self._runs[i] == self._n:
                stable |= bit

        if home | minimum | maximum:
            count, requested, reason = 0, True, "open"
        else:
            count = min(self._n, prior.clean_count + 1)
            requested = prior.diagnostic_requested
            reason = ("qualifying" if count < self._n else
                      "awaiting acknowledgement" if requested else "qualified")
        self._report = Report(reason, requested, count, home, minimum,
                              maximum, True, stable)
        return self._report
