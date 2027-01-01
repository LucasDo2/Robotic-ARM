"""Single-owner synchronous diagnostic model. All times are integer microseconds."""
from dataclasses import dataclass
from typing import Protocol

SDA, SCL, TX_REQUEST, RX_BLANK_REQUEST, UART_TX, UART_RX = 39, 41, 47, 42, 40, 48
BUS_HZ = 100_000
U3, U4 = 0x20, 0x21
INPUT, OUTPUT, POLARITY, CONFIG = range(4)
INHIBIT = 2
BAUD = 115200
BIT = (1_000_000 + BAUD - 1) // BAUD
SETTLE, GUARD, STAGGER = 2, 15, 10_000
MAX_AGE, IO_LIMIT, RX_LIMIT = 100_000, 2000, 3000


class Trip(Exception):
    pass


@dataclass(frozen=True)
class Power:
    stamp: int
    logic_ok: bool
    branches_ok: bool


class Clock(Protocol):
    def now(self) -> int: ...
    def advance(self, us: int) -> None: ...


class Port(Protocol):
    epoch: int
    power: Power
    tx_high: bool
    def gates(self, request: bool, blank: bool) -> None: ...
    def register(self, chip: int, reg: int, value: int | None,
                 limit: int) -> int | None: ...
    def start(self, symbols: int) -> int: ...
    def shift_complete(self) -> tuple[int, int] | None: ...
    def response(self) -> tuple[int, int, int] | None: ...


def require(condition, reason):
    if not condition:
        raise Trip(reason)


def duration(symbols):
    return (symbols * 10_000_000 + BAUD - 1) // BAUD  # simulated 8N1


class Sequencer:
    def __init__(self, io: Port, clock: Clock):
        self.io, self.clock = io, clock
        self.last = clock.now()
        self.state = "off"
        self.faults = ()
        self.io.gates(False, True)

    def _stop(self):
        self.io.gates(False, True)
        self.state = "locked"
        # One bounded attempt. Never rewrite selector against unknown inhibit.
        try:
            self.io.register(U4, OUTPUT, INHIBIT, IO_LIMIT)
        except OSError:
            pass

    def reset(self):
        self._stop()

    def _check(self):
        require(self.state != "locked", "reset during operation")
        t = self.clock.now()
        require(t >= self.last, "clock reversed")
        self.last = t
        p = self.io.power
        require(self.io.epoch == self.epoch, "controller reset")
        require(isinstance(p, Power) and p.logic_ok is True and p.branches_ok is True
                and type(p.stamp) is int and 0 <= t - p.stamp <= MAX_AGE,
                "power report")
        if self.deadline is not None:
            require(t <= self.deadline, "stale diagnostic")
        return t

    def _wait(self, us):
        before = self._check()
        self.clock.advance(us)
        require(self._check() == before + us, "clock stalled or late")

    def _bus(self, chip, reg, value=None):
        start = self._check()
        result = self.io.register(chip, reg, value, IO_LIMIT)
        require(self._check() - start <= IO_LIMIT, "bus timeout")
        if value is None:
            require(type(result) is int and 0 <= result <= 255, "missing read")
        return result

    def _verify(self, chip, reg, value):
        require(self._bus(chip, reg) == value, "readback mismatch")

    def _write(self, chip, reg, value):
        self._bus(chip, reg, value)
        self._verify(chip, reg, value)

    def _inspect(self):
        for chip, config, latch in ((U4, 0xfc, self.b), (U3, 0, self.a)):
            self._verify(chip, CONFIG, config)
            self._verify(chip, POLARITY, 0)
            self._verify(chip, OUTPUT, latch)
            pins = self._bus(chip, INPUT)
            require((pins ^ latch) & ~config == 0, "stuck output")
            if chip == U4:
                self.faults = tuple(i for i in range(1, 7) if not pins & (2 << i))
                require(not self.faults, f"branch fault {self.faults}")

    def recover(self):
        """Explicit startup or operator recovery, including retained outputs."""
        self.io.gates(False, True)
        self.epoch, self.deadline = self.io.epoch, None
        self.state = "starting"
        try:
            self.a, self.b = 0, INHIBIT
            self._write(U4, OUTPUT, self.b)
            self._write(U3, OUTPUT, self.a)
            for chip, config in ((U4, 0xfc), (U3, 0)):
                self._write(chip, POLARITY, 0)
                self._write(chip, CONFIG, config)
            self._inspect()
            for branch in range(1, 7):
                if branch < 6:
                    self.a |= 4 << branch
                    self._write(U3, OUTPUT, self.a)
                else:
                    self.b |= 1
                    self._write(U4, OUTPUT, self.b)
                self._wait(STAGGER)
                self._inspect()
            self.state = "ready"
        except Exception:
            self._stop()
            raise

    def poll(self):
        require(self.state == "ready", "explicit recovery required")
        try:
            self._inspect()
        except Exception:
            self._stop()
            raise

    def exchange(self, channel, issued, symbols=1):
        """Return a diagnostic timestamp only. No payload or framing."""
        require(self.state == "ready", "explicit recovery required")
        try:
            require(type(channel) is int and 1 <= channel <= 6 and
                    type(symbols) is int and 1 <= symbols <= 64, "invalid request")
            require(type(issued) is int and issued <= self._check(), "future request")
            self.deadline = issued + MAX_AGE
            self.state = "busy"
            self.io.gates(False, True)
            self._write(U4, OUTPUT, self.b)
            self._inspect()
            self.a = (self.a & 0xf8) | (channel - 1)
            self._write(U3, OUTPUT, self.a)
            self._inspect()
            self._wait(SETTLE)
            require(self.io.tx_high, "TX not idle")
            self.b &= ~INHIBIT
            self._write(U4, OUTPUT, self.b)
            self._inspect()
            require(self.io.tx_high, "TX not idle")
            self.io.gates(True, True)
            self._idle(GUARD)
            start = self._check()
            ticket = self.io.start(symbols)
            while True:
                now = self._check()
                require(now <= start + duration(symbols) + 100, "shift timeout")
                done = self.io.shift_complete()
                if done is not None:
                    require(done == (ticket, now) and now >= start + duration(symbols),
                            "invalid stop event")
                    break
                self._wait(1)
            self._idle(BIT)
            self.io.gates(False, True)
            self._idle(GUARD)
            self.io.gates(False, False)
            while True:
                t = self._check()
                require(t <= now + RX_LIMIT, "response timeout")
                event = self.io.response()
                if event is not None:
                    require(event == (ticket, channel, t) and t >= now + 100,
                            "invalid response")
                    break
                self._wait(1)
            self.io.gates(False, True)
            self.b |= INHIBIT
            self._write(U4, OUTPUT, self.b)
            self._inspect()
            self.deadline = None
            self.state = "ready"
            return t
        except Exception:
            self._stop()
            raise

    def _idle(self, us):
        for _ in range(us):
            require(self.io.tx_high, "TX low")
            self._wait(1)
        require(self.io.tx_high, "TX low")

