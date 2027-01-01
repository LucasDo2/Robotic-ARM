import random
import unittest

from optical import Encoder, Health as H


class OpticalTests(unittest.TestCase):
    def setUp(self):
        self.e = Encoder()

    def lock(self, t=0):
        self.assertIsNone(self.e.capture(t, 2, 0).count)
        sample = self.e.capture(t+1, 0, 1, qualified=True)
        self.assertEqual((sample.health, sample.count), (H.OK, 0))

    def fault(self, sample, reason):
        self.assertEqual(sample.health, reason)
        self.assertIsNone(sample.count)
        self.assertIsNone(sample.degrees)

    def test_boot_high_and_static_qualification_are_insufficient(self):
        self.fault(self.e.read(0), H.RESET)
        for t, ab, z, q in [(0,0,1,True),(1,0,1,True),(2,1,0,True),
                            (3,0,1,False),(4,0,1,True)]:
            self.fault(self.e.capture(t, ab, z, qualified=q), H.SEEK)
        self.lock(5)

    def test_reset_and_new_reference(self):
        self.lock()
        self.e.reset()
        self.fault(self.e.read(2), H.RESET)
        self.fault(self.e.capture(3, 0, 1, qualified=True), H.SEEK)
        self.lock(4)

    def test_all_ab_pairs(self):
        for a in range(4):
            for b in range(4):
                with self.subTest(a=a,b=b):
                    self.e.reset()
                    self.e.capture(0,a,0)
                    self.fault(self.e.capture(1,b,0), H.ILLEGAL if a^b == 3 else H.SEEK)

    def test_forward_reverse_all_phases_and_wiring(self):
        for swap in (False, True):
            for phase in (0,1,3,2):
                for direction in (-1,1):
                    e = Encoder(swap=swap, index_ab=phase)
                    ring = (0,2,3,1) if swap else (0,1,3,2)
                    for i in range(-1, 577):
                        ab = ring[(ring.index(phase)+direction*i)%4]
                        s = e.capture(i+1,ab,int(i%192==0),qualified=i==0)
                        if i >= 0:
                            self.assertEqual(s.count, direction*i%192)
                            self.assertEqual(s.degrees, s.count*1.875)

    def test_random_reversals_and_heartbeats(self):
        self.lock()
        rng = random.Random(765)
        pos = 0
        for t in range(2,20002):
            pos += rng.choice((-1,0,1))
            s = self.e.capture(t,(0,1,3,2)[pos%4],int(pos%192==0))
            self.assertEqual(s.count,pos%192)

    def test_missing_index_both_directions(self):
        for ring in ((0,1,3,2),(0,2,3,1)):
            self.e.reset()
            self.lock()
            for i in range(1,192):
                self.assertIsNotNone(self.e.capture(i+1,ring[i%4],0).count)
            self.fault(self.e.capture(193,0,0),H.MISSING)

    def test_extra_index_cannot_rezero(self):
        self.lock()
        for t, ab in enumerate((1,3,2),2):
            self.e.capture(t,ab,0)
        self.fault(self.e.capture(5,0,1,qualified=True),H.WRONG)
        self.fault(self.e.capture(6,2,0),H.SEEK)
        self.fault(self.e.capture(7,0,1),H.SEEK)
        self.lock(8)

    def test_index_width_chatter_and_wrong_phase(self):
        for ab,z,reason in [(1,1,H.STUCK),(0,0,H.WRONG)]:
            self.e.reset()
            self.lock()
            self.fault(self.e.capture(2,ab,z),reason)
        self.fault(self.e.capture(3,1,1),H.WRONG)

    def test_illegal_gap_and_bad_input(self):
        for ab,z,intact,reason in [(3,0,True,H.ILLEGAL),(1,0,False,H.LOST),
                                    (4,0,True,H.INVALID),(1,2,True,H.INVALID),
                                    (True,0,True,H.INVALID)]:
            self.e.reset()
            self.lock()
            self.fault(self.e.capture(2,ab,z,intact=intact,qualified=True),reason)
            self.fault(self.e.capture(3,0,1,qualified=True),H.SEEK)

    def test_polling_and_timeout(self):
        self.lock()
        s = self.e.read(50)
        self.assertEqual((s.family,s.version,s.acquisition,s.count),("optical-abz",2,2,0))
        self.fault(self.e.read(51),H.STALE)
        self.fault(self.e.capture(52,0,1,qualified=True),H.STALE)
        self.lock(53)
        self.e.capture(55,1,0)
        self.fault(self.e.capture(105,0,1,qualified=True),H.STALE)
        self.fault(self.e.capture(106,0,1),H.SEEK)
        self.lock(107)

    def test_stationary_and_counter_rollover(self):
        self.lock(2**32-3)
        self.e._seq = 0xfffffffe
        for i in range(1,101):
            s = self.e.capture(2**32-2+i*49,0,1)
            self.assertEqual((s.acquisition,s.count),((0xfffffffe+i)%2**32,0))
        self.fault(self.e.read(0),H.CLOCK)
        self.fault(self.e.capture(1,2,0),H.CLOCK)

    def test_axis_isolation_and_configuration(self):
        axes = [Encoder() for _ in range(6)]
        for e in axes:
            e.capture(0,1,0)
            e.capture(1,0,1,qualified=True)
        axes[4].capture(2,3,0)
        self.assertEqual([e.read(2).count for e in axes],[0,0,0,0,None,0])
        for kw in (dict(timeout_ms=0),dict(index_ab=4),dict(swap=1)):
            with self.assertRaises(ValueError):
                Encoder(**kw)


if __name__ == "__main__":
    unittest.main()


