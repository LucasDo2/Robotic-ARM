import unittest
from dataclasses import replace
from field_inputs import Bus, Read, Status, Observer
from qualification import Attempt, Sample, Config, Datum

PINS = (0, 3, 8, 16, 19, 24)
GOOD = Config(7, True, 0, 0, bytes([255, 255]), bytes(2))


def sample(n, axis=1, level=False, extra=0):
    raw = (extra | (int(level) << PINS[axis-1])).to_bytes(4, "little")
    t = 3*n
    reads = [Read(Bus.FIELD, 32+i, n, t+i, Status.OK, raw[i*2:i*2+2])
             for i in range(2)]
    return Sample(t+1, *reads, (GOOD, GOOD),
                  Datum(axis, 7, n, t, True, True, bool(level)) if n >= 11 else None,
                  n == 2)


def trace(axis=1):
    return [sample(n, axis, int(level))
            for n, level in enumerate("00001111000011", 1)]


def replay(frames, axis=1):
    a = Attempt(axis, 7)
    for s in frames:
        a.observe(s)
    return a


def controller_projection(valid, hit, phase):
    # Only the relevant branches. Assume other checks pass and tick is due.
    if not valid:
        return "Fault::Input"
    if hit and phase == "seek":
        return "backoff"
    if hit and phase == "latch":
        return "set reference bit"
    return phase


class Qualification(unittest.TestCase):
    def blocked(self, a, reason):
        self.assertEqual(a.reason, reason)
        self.assertFalse(a.referenced)

    def test_direct_mapping_and_validity_only_bypass(self):
        o = Observer(max_age=5, samples=2)
        for n, s in enumerate(trace(), 1):
            r = o.acquire(s.now, s.u1, s.u2)
            if s.acknowledge:
                self.assertTrue(o.acknowledge(s.now).valid)
            if n in (5, 13):
                self.assertEqual((r.reason, r.home, r.rail_present), ("open", 1, True))
                phase = "seek" if n == 5 else "latch"
                self.assertEqual(controller_projection(r.valid, r.home, phase), "Fault::Input")
                if n == 13:
                    self.assertEqual(controller_projection(True, r.home, phase), "set reference bit")

    def test_all_axes_and_phases(self):
        for axis in range(1, 7):
            a = Attempt(axis, 7)
            for n, s in enumerate(trace(axis), 1):
                a.observe(s)
                self.assertEqual(a.state, "baseline" if n < 2 else "seek" if n < 6
                                 else "backoff" if n < 10 else "latch" if n < 14
                                 else "corroborated")
                self.assertEqual(a.referenced, n == 14)
            self.assertFalse(a.report.valid)

    def test_same_nc_history_no_cause_bit(self):
        frames = trace()
        absent = [replace(s, datum=None) if i >= 13 else s
                  for i, s in enumerate(frames, 1)]
        self.assertEqual([(s.u1, s.u2) for s in frames], [(s.u1, s.u2) for s in absent])
        for cause in ("contact", "broken wire"):
            with self.subTest(unobservable=cause):
                self.blocked(replay(absent), "datum")
        self.assertTrue(replay(frames).referenced)

    def test_datum_every_latch_sample(self):
        f = trace()
        for i in range(10, 14):
            d = f[i].datum
            for change in [dict(axis=2), dict(epoch=6), dict(acquisition=i),
                           dict(tick=d.tick-1), dict(tick=d.tick+2), dict(independent=False),
                           dict(qualified=False), dict(at_mark=not d.at_mark), None]:
                bad = replace(f[i], datum=replace(d, **change) if change else None)
                self.blocked(replay(f[:i]+[bad]+f[i+1:]), "datum")

    def test_wrong_state_axis_and_chatter(self):
        f = trace()
        for n, level, reason in [(1,1,"startup open"), (3,1,"early edge"),
                                 (7,0,"early edge"), (11,1,"early edge"),
                                 (6,0,"chatter"), (14,0,"chatter")]:
            self.blocked(replay(f[:n-1]+[sample(n, level=level)]+f[n:]), reason)
        for n in range(1, 15):
            self.blocked(replay(f[:n-1]+[sample(n, extra=1<<24)]), "other HOME")

    def test_limits_override_final_datum(self):
        for pin in PINS:
            for mask in (2, 4, 6):
                self.blocked(replay(trace()[:-1]+[sample(14, level=True, extra=mask<<pin)]), "limit")
        self.blocked(replay(trace()[:-1]+[sample(14, level=True, extra=2 | (4<<24))]), "limit")

    def test_transport_and_rail(self):
        f = trace()
        s = f[-1]
        for bad, reason in [
            (replace(s, u1=replace(s.u1, tick=41)), "skew or wrap"),
            (replace(s, u2=replace(s.u2, acquisition=15)), "mixed acquisition"),
            (replace(s, u1=replace(s.u1, status=Status.TIMEOUT)), "TIMEOUT"),
            (replace(s, u2=replace(s.u2, bus=Bus.ANGLE)), "source"),
            (replace(s, u1=replace(s.u1, tick=37)), "stale or future"),
            (replace(s, u2=replace(s.u2, data=b"\0\x08")), "rail"),
            (f[-2], "replay"), (replace(s, now=39), "clock"),
            (replace(s, now=45), "stale")]:
            self.blocked(replay(f[:-1]+[bad,s]), reason)

    def test_reset_and_readback(self):
        for i in (0, 1):
            for changes in [dict(epoch=8), dict(verified=False), dict(bank=1),
                            dict(seqop=1), dict(iodir=bytes(2)), dict(ipol=b"\1\0")]:
                configs = [GOOD, GOOD]
                configs[i] = replace(GOOD, **changes)
                self.blocked(replay(trace()[:-1]+[replace(trace()[-1], configs=tuple(configs))]),
                             "configuration or reset")

    def test_silence_manual_baseline_and_timeout(self):
        a = replay(trace())
        a.poll(48)
        self.blocked(a, "stale")
        self.blocked(replay([replace(s, acknowledge=False) for s in trace()]), "startup open")
        self.blocked(replay([sample(n) for n in range(1, 16)]), "expired attempt")
