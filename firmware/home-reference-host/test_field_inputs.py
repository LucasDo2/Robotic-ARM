import unittest
from dataclasses import replace

from field_inputs import Bus, Read, Status, Observer


def pair(n, t=None, data=b'\0\0\0\0'):
    return [Read(Bus.FIELD, 32+i, n, n if t is None else t,
                 Status.OK, data[2*i:2*i+2]) for i in range(2)]


def new():
    return Observer(max_age=5, samples=3)


def primed():
    o = new()
    for n in range(1, 4):
        o.acquire(n, *pair(n))
    o.acknowledge(3)
    return o


class FieldTests(unittest.TestCase):
    def blocked(self, r, reason):
        self.assertTrue(r.diagnostic_requested)
        self.assertFalse(r.valid)
        self.assertEqual(r.reason, reason)
        self.assertEqual(r.clean_count, 0)

    def test_all_returns_and_unused(self):
        # Independent physical bit positions in GPA1, GPB1, GPA2, GPB2 order.
        pins = [0, 1, 2, 3, 4, 5, 8, 9, 10, 16, 17, 18, 19, 20, 21, 24, 25, 26]
        for bit in range(32):
            with self.subTest(bit=bit):
                r = primed().acquire(4, *pair(4, data=(1 << bit).to_bytes(4, 'little')))
                if bit == 27:
                    self.blocked(r, "rail")
                    self.assertIs(r.rail_present, False)
                    self.assertIsNone(r.home)
                elif bit in pins:
                    self.blocked(r, "open")
                    axis, kind = divmod(pins.index(bit), 3)
                    expected = [0, 0, 0]
                    expected[kind] = 1 << axis
                    self.assertEqual([r.home, r.minimum, r.maximum], expected)
                else:
                    self.assertTrue(r.valid)
        r = primed().acquire(4, *pair(4, data=bytes.fromhex("ffffff f7")))
        self.assertEqual((r.home, r.minimum, r.maximum), (63, 63, 63))
        self.blocked(r, "open")

    def test_each_expander(self):
        for i in range(2):
            for reason, changes in [
                ("source", dict(bus=Bus.ANGLE)), ("source", dict(address=33-i)),
                ("NACK", dict(status=Status.NACK)), ("TIMEOUT", dict(status=Status.TIMEOUT)),
                ("PARTIAL", dict(status=Status.PARTIAL)), ("length", dict(data=b"")),
                ("length", dict(data=b"x")), ("length", dict(data=b"xyz")),
                ("mixed acquisition", dict(acquisition=5)), ("replay", dict(acquisition=3)),
                ("stale or future", dict(tick=5)), ("partial", None)
            ]:
                with self.subTest(i=i, case=changes):
                    p = pair(4)
                    p[i] = replace(p[i], **changes) if changes else None
                    o = primed()
                    r = o.acquire(4, *p)
                    self.blocked(r, reason)
                    self.assertIsNone(r.minimum)
                    self.blocked(o.acquire(4, *pair(4)), "replay")
        self.blocked(primed().acquire(4, *pair(4), diagnostic_fault=True),
                     "diagnostic input")

    def test_startup_and_recovery(self):
        o = new()
        self.blocked(o.poll(0), "startup")
        for start in (1, 5):
            for i in range(3):
                n = start + i
                r = o.acquire(n, *pair(n))
                self.assertEqual(r.clean_count, i+1)
                self.assertFalse(r.valid)
                if i < 2:
                    self.assertFalse(o.acknowledge(n).valid)
            self.assertTrue(o.acquire(n+1, *pair(n+1, data=b'\0\0\0\x08')).diagnostic_requested)
            self.blocked(o.acknowledge(n+1), "rail")
        for i in range(9, 16):
            self.assertFalse(o.acquire(i, *pair(i)).valid)
        self.assertTrue(o.acknowledge(15).valid)
        self.assertTrue(o.acquire(16, *pair(16)).valid)
        self.blocked(o.acquire(17, None, None), "partial")
        self.assertFalse(o.acquire(18, *pair(18)).valid)

    def test_cache_and_order(self):
        o = new()
        o.acquire(1, *pair(1))
        for _ in range(10):
            self.assertEqual(o.poll(2).clean_count, 1)
        self.blocked(o.acquire(2, *pair(1)), "replay")
        self.blocked(o.acquire(2, *pair(2, 1)), "capture order")
        self.blocked(o.acquire(3, *pair(1, 3)), "replay")
        self.blocked(o.acquire(4, pair(4)[0], pair(4, 3)[1]), "capture order")
        self.assertEqual(o.acquire(5, *pair(5)).clean_count, 1)

    def test_age_gap_and_clock(self):
        o = primed()
        self.assertTrue(o.poll(8).valid)
        self.blocked(o.acknowledge(9), "stale")
        self.blocked(primed().poll(2), "clock")
        self.blocked(primed().acquire(2, *pair(4, 2)), "clock")
        self.blocked(primed().poll(3 + 2**31), "clock")
        self.blocked(new().acquire(10, pair(1, 4)[0], pair(1, 10)[1]), "stale or future")
        self.assertEqual(new().acquire(10, pair(1, 5)[0], pair(1, 10)[1]).clean_count, 1)
        r = primed().acquire(9, *pair(9))
        self.assertEqual(r.clean_count, 1)
        self.assertTrue(r.diagnostic_requested)

    def test_wrap(self):
        o = new()
        for i, t in enumerate([0xfffffffd, 0xfffffffe, 0xffffffff]):
            o.acquire(t, *pair(i, t))
        self.assertTrue(o.acknowledge(0).valid)
        self.assertTrue(o.poll(4).valid)
        self.blocked(o.poll(5), "stale")
        o = new()
        r = o.acquire(1, pair(1, 0xffffffff)[0], pair(1, 0)[1])
        self.assertEqual(r.clean_count, 1)
        self.assertEqual(o.acquire(1, *pair(2, 1)).clean_count, 2)
        self.blocked(o.acquire(2, *pair(3, 0xffffffff)), "capture order")

    def test_home_chatter(self):
        o = primed()
        for n, level in enumerate([1, 0, 1, 0, 1, 1, 1, 0, 0, 0], 4):
            r = o.acquire(n, *pair(n, data=bytes([level, 0, 0, 0])))
            self.assertEqual(r.home, level)
            self.assertTrue(r.diagnostic_requested)
            self.assertEqual(r.home_stable_mask, 63 if n in (10, 13) else 62)
            if level:
                self.blocked(r, "open")
            if n < 13:
                self.assertFalse(o.acknowledge(n).valid)
        self.assertTrue(o.acknowledge(13).valid)

    def test_config(self):
        for age, count in [(0, 3), (2**31, 3), (1, 1), (1, 65536)]:
            with self.assertRaises(ValueError):
                Observer(max_age=age, samples=count)


if __name__ == "__main__":
    unittest.main(verbosity=2)
