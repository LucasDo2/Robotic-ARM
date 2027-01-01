"""Host-only optical acquisition model. No device or transport access."""
from dataclasses import dataclass
from enum import Enum

CPR = 48 * 4
MASK = 0xffff_ffff
RING = (0, 1, 3, 2)  # AB, A is the high bit


class Health(str, Enum):
    RESET = "reset"
    SEEK = "unreferenced"
    OK = "referenced"
    INVALID = "invalid-input"
    LOST = "capture-loss"
    ILLEGAL = "illegal-ab"
    WRONG = "unexpected-index"
    MISSING = "missing-index"
    STUCK = "index-too-wide"
    STALE = "stale"
    CLOCK = "time-regression"


@dataclass(frozen=True)
class Snapshot:
    acquisition: int
    health: Health
    count: int | None
    family: str = "optical-abz"
    version: int = 2

    @property
    def degrees(self):
        return None if self.count is None else self.count * 360 / CPR


class Encoder:
    """Single serialized producer. Times are unwrapped host milliseconds."""

    def __init__(self, *, swap=False, timeout_ms=50, index_ab=0):
        if (type(swap) is not bool or type(timeout_ms) is not int or
                timeout_ms <= 0 or type(index_ab) is not int or index_ab not in RING):
            raise ValueError("invalid encoder configuration")
        self._sign = -1 if swap else 1
        self._phase = index_ab
        self._timeout = timeout_ms
        self.reset()

    def reset(self):
        self._last = self._clock = None
        self._seq = 0
        self._forget(Health.RESET)

    def _forget(self, reason):
        self._ab = self._z = self._count = None
        self._health = reason
        return self._snapshot()

    def _snapshot(self):
        return Snapshot(self._seq, self._health, self._count)

    def _check(self, ms):
        if type(ms) is not int or ms < 0 or (
                self._clock is not None and ms < self._clock):
            self._forget(Health.CLOCK)
            return False
        self._clock = ms
        if self._last is not None and ms - self._last >= self._timeout:
            self._last = None
            self._forget(Health.STALE)
        return True

    def read(self, ms):
        """Polling cannot advance acquisition or renew the health deadline."""
        self._check(ms)
        return self._snapshot()

    def capture(self, ms, ab, z, *, qualified=False, intact=True):
        """Every AB transition plus independent live heartbeats, atomic gated Z.
        qualified is a fresh external authorization of this index crossing only.
        intact=False reports a gap, overrun or unhealthy acquisition chain.
        """
        if not self._check(ms):
            return self._snapshot()
        if intact is not True:
            return self._forget(Health.LOST)
        if (type(ab) is not int or ab not in RING or type(z) is not int
                or z not in (0, 1) or type(qualified) is not bool):
            return self._forget(Health.INVALID)
        gap = self._health == Health.STALE and self._last is None
        self._last = ms
        self._seq = (self._seq + 1) & MASK
        if self._ab is None:
            if z and ab != self._phase:
                return self._forget(Health.WRONG)
            self._health = Health.STALE if gap else Health.SEEK
        else:
            delta = (RING.index(ab) - RING.index(self._ab)) % 4
            if delta == 2:
                return self._forget(Health.ILLEGAL)
            if z and self._z and delta:
                return self._forget(Health.STUCK)
            if (z and ab != self._phase) or (not delta and z != self._z):
                return self._forget(Health.WRONG)
            if self._health == Health.STALE:
                self._health = Health.SEEK
            if self._count is not None:
                step = -1 if delta == 3 else delta
                self._count = (self._count + self._sign * step) % CPR
                if z and self._count:
                    return self._forget(Health.WRONG)
                if not z and not self._count:
                    return self._forget(Health.MISSING)
            elif z and not self._z and qualified:
                self._count = 0
                self._health = Health.OK
        self._ab, self._z = ab, z
        return self._snapshot()


if __name__ == "__main__":
    import json
    from dataclasses import asdict

    encoder = Encoder()
    for sample in (encoder.read(0), encoder.capture(1, 2, 0),
                   encoder.capture(2, 0, 1, qualified=True),
                   encoder.capture(3, 2, 0), encoder.read(53)):
        print(json.dumps(asdict(sample)))

