"""Independent protocol oracle. Does not load or execute the C++ header."""
import binascii
import struct
import unittest

BODY = struct.Struct("<BBBBHIHB")
POLL = bytes.fromhex("a50101063412000000000000007682")
REPLY = bytes.fromhex("a50102063412efcdab89bc0a031724")


def seal(body):
    return bytes(body) + struct.pack("<H", binascii.crc_hqx(body, 65535))


def frame(kind, joint, seq, count=0, angle=0, flags=0):
    return seal(BODY.pack(165, 1, kind, joint, seq, count, angle, flags))


def read(data):
    if data is None or len(data) != 15 or seal(data[:13]) != data:
        return None
    magic, ver, kind, joint, seq, count, angle, flags = BODY.unpack(data[:13])
    if (magic, ver) != (165, 1) or joint not in range(1, 7):
        return None
    if kind not in (1, 2) or angle > 4095 or flags > 31:
        return None
    if kind == 1 and (count or angle or flags):
        return None
    return kind, joint, seq, count, angle, flags


class Receiver:
    def __init__(self, joint=1, seq=0):
        self.joint, self.seq = joint, seq
        self.event = 0
        self.start = self.count = self.sample = None

    def poll(self, t):
        if t < self.event:
            self.sample = None
        self.event = max(t, self.event)
        self.start = t
        self.seq = (self.seq + 1) % 65536
        return frame(1, self.joint, self.seq)

    def current(self, t):
        if self.sample and self.event <= t < self.sample[2] + 50:
            return self.sample

    def accept(self, data, t):
        sent, previous = self.start, self.event
        self.start = self.sample = None
        self.event = max(t, previous)
        if sent is None:
            return 'unsolicited'
        if sent < previous or not sent <= t < sent + 50:
            return 'expired'
        fields = read(data)
        if not fields or fields[0] != 2:
            return 'malformed'
        _, joint, seq, n, angle, flags = fields
        if joint != self.joint:
            return 'wrong_joint'
        if seq != self.seq:
            return 'wrong_sequence'
        if flags & 16:
            self.count = n
            return 'restarted'
        old = self.count
        if old is None or 1 <= (n-old) % (2**32) <= 2147483647:
            self.count = n
        if flags != 3:
            return 'sensor_fault'
        if old is None:
            return 'baseline'
        if old == self.count:
            return 'stale'
        self.sample = angle, n, t
        return 'fresh'

    def step(self, t, n, flags=3, delay=0):
        self.poll(t)
        return self.accept(frame(2, self.joint, self.seq, n, 42, flags), t+delay)


class Tests(unittest.TestCase):
    def test_vectors(self):
        self.assertEqual(binascii.crc_hqx(b'123456789', 65535), 0x29b1)
        self.assertEqual(frame(1, 6, 4660), POLL)
        self.assertEqual(frame(2, 6, 4660, 2309737967, 2748, 3), REPLY)
        self.assertEqual(read(REPLY), (2, 6, 4660, 2309737967, 2748, 3))

    def test_corruption(self):
        self.assertIsNone(read(None))
        for packet in POLL, REPLY:
            for i in range(15):
                self.assertIsNone(read(packet[:i]))
                for m in range(1, 256):
                    b = bytearray(packet)
                    b[i] ^= m
                    self.assertIsNone(read(b))
            self.assertIsNone(read(packet + b'!'))

    def test_resealed(self):
        for packet in POLL, REPLY:
            for i in range(13):
                for v in range(256):
                    b = bytearray(packet[:13])
                    b[i] = v
                    valid = (b[:2] == b'\xa5\x01' and 1 <= b[3] <= 6 and
                             ((b[2] == 1 and not any(b[6:])) or
                              (b[2] == 2 and b[11] < 16 and b[12] < 32)))
                    decoded = read(seal(b))
                    self.assertEqual(decoded is not None, valid)
                    if valid:
                        self.assertEqual(frame(*decoded), seal(b))

    def test_wrap_reset(self):
        r = Receiver(seq=65534)
        for t, (n, flags, expected) in enumerate([
                (4294967295, 3, 'baseline'), (0, 3, 'fresh'), (0, 3, 'stale'),
                (4294967295, 3, 'stale'), (2147483648, 3, 'stale'),
                (2147483647, 3, 'fresh'), (1, 19, 'restarted'),
                (1, 3, 'stale'), (2, 3, 'fresh')]):
            self.assertEqual(r.step(t, n, flags), expected)
            self.assertEqual(bool(r.current(t)), expected == 'fresh')
            if t == 1:
                self.assertEqual(r.seq, 0)

    def test_high_watermark_wrap(self):
        r = Receiver()
        self.assertEqual(r.step(0, 0x89abcdef), "baseline")
        self.assertEqual(r.step(1, 0x89abcdf0), "fresh")
        self.assertEqual(r.step(2, 0x89abcdf0), "stale")
        self.assertEqual(r.step(3, 0x89abcdef), "stale")
        self.assertEqual(r.step(4, 0x09abcdf0), "stale")
        self.assertEqual(r.step(5, 0), "fresh")
        self.assertEqual(r.step(6, 0xffffffff), "stale")

    def test_flags(self):
        for f in range(256):
            r = Receiver()
            r.step(0, 1)
            self.assertEqual(r.step(1, 2), 'fresh')
            want = ('malformed' if f >= 32 else 'restarted' if f & 16 else
                    'fresh' if f == 3 else 'sensor_fault')
            self.assertEqual(r.step(2, 3, f), want)
            self.assertEqual(bool(r.current(2)), f == 3)
            self.assertEqual(r.step(3, 3), 'fresh' if f >= 32 else 'stale')

    def test_deadlines(self):
        r = Receiver()
        r.step(0, 1)
        self.assertEqual(r.step(1, 2, delay=49), 'fresh')
        r.poll(99)
        self.assertEqual(r.current(99), (42, 2, 50))
        self.assertIsNone(r.current(100))
        self.assertEqual(r.accept(frame(2, 1, 3, 3, 42, 3), 149), 'expired')
        self.assertEqual(r.step(150, 3), 'fresh')
        self.assertEqual(r.step(149, 4, delay=2), 'expired')
        self.assertIsNone(r.current(151))
        self.assertEqual(r.step(152, 4, delay=-1), 'expired')

    def test_rejections(self):
        good = frame(2, 1, 3, 3, 42, 3)
        for data, expected in [(frame(2, 2, 3), 'wrong_joint'),
                               (frame(2, 1, 2), 'wrong_sequence'),
                               (POLL, 'malformed'), (good[:-1], 'malformed'),
                               (good[:-1]+bytes([good[-1]^1]), 'malformed')]:
            r = Receiver()
            r.step(0, 1)
            r.step(1, 2)
            r.poll(2)
            self.assertEqual(r.accept(data, 2), expected)
            self.assertIsNone(r.current(2))
            self.assertEqual(r.accept(good, 2), 'unsolicited')
            self.assertEqual(r.step(3, 3), 'fresh')


if __name__ == '__main__':
    unittest.main(verbosity=2)
