"""Deterministic virtual clock and six private PHYs. No device access."""
from sequencer import U3, U4, CONFIG, OUTPUT, INPUT, Power, duration


class VirtualClock:
    def __init__(self):
        self.time = 0
        self.tick = lambda: None

    def now(self):
        return self.time

    def advance(self, us):
        self.time += us
        self.tick()


class Cabinet:
    def __init__(self, clock):
        self.clock = clock
        self.epoch = self.count = self.ticket = 0
        self.power = Power(clock.now(), True, True)
        self.tx_high = True
        self.regs = {chip: [0, 255, 0, 255] for chip in (U3, U4)}
        self.fault_mask = 0
        self.stuck = {U3: 0, U4: 0}
        self.errors = {}
        self.trace = []
        self.delay = 150
        self.no_stop = False
        self.gates(False, True)

    def pins(self, chip):
        _, latch, polarity, config = self.regs[chip]
        external = 0 if chip == U3 else 2 | ((63 ^ self.fault_mask) << 2)
        return ((external & config) | (latch & ~config)) ^ self.stuck[chip]

    def gates(self, request, blank):
        self.request, self.blank = request, blank
        selected = self.pins(U3) & 7
        drivers = tuple(request and not self.pins(U4) & 2 and selected == i
                        and self.power.logic_ok for i in range(6))
        self.trace.append((self.clock.now(), "gate", request, blank, drivers))

    def register(self, chip, reg, value, limit):
        self.count += 1
        self.trace.append((self.clock.now(), "bus", chip, reg, value))
        err = self.errors.get(self.count)
        if err == "stuck":
            self.clock.advance(limit)
            raise TimeoutError("stuck bus")
        if err == "nack":
            raise OSError("NACK")
        self.clock.advance(limit + 1 if err == "late" else 350)
        if value is not None:
            self.regs[chip][reg] = value
            return
        read = self.pins(chip) ^ self.regs[chip][2] if reg == INPUT else self.regs[chip][reg]
        if err == "missing":
            return None
        return read ^ int(err == "flip")

    def start(self, symbols):
        self.ticket += 1
        self.channel = 1 + (self.pins(U3) & 7)
        self.stop = self.clock.now() + duration(symbols)
        self.trace.append((self.clock.now(), "start", self.channel))
        self.fifo_empty = True
        return self.ticket

    def shift_complete(self):
        if not self.no_stop and self.clock.now() >= self.stop:
            self.trace.append((self.clock.now(), "stop"))
            return self.ticket, self.stop

    def response(self):
        if self.delay is not None and self.clock.now() >= self.stop + self.delay:
            self.trace.append((self.clock.now(), "rx"))
            return self.ticket, self.channel, self.stop + self.delay

