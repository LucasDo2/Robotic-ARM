import unittest
from mock_io import Cabinet, VirtualClock
from sequencer import Sequencer, Trip, U3, U4, Power


class Tests(unittest.TestCase):
    def build(self, ready=True):
        self.c = VirtualClock()
        self.m = Cabinet(self.c)
        self.s = Sequencer(self.m, self.c)
        if ready:
            self.s.recover()
            self.refresh()

    def refresh(self):
        self.m.power = Power(self.c.now(), True, True)

    def run_link(self):
        return self.s.exchange(6, self.c.now(), 4)

    def closed(self, action):
        with self.assertRaises((Trip, OSError)):
            action()
        self.assertEqual(self.s.state, "locked")
        self.assertEqual((self.m.request, self.m.blank), (False, True))
        count = self.m.count
        with self.assertRaises(Trip):
            self.run_link()
        self.assertEqual(count, self.m.count)

    def test_retained_startup(self):
        self.build(False)
        self.m.regs = {U3: [0, 253, 0, 0], U4: [0, 1, 0, 252]}
        self.s.recover()
        writes = [(t, *args) for t, kind, *args in self.m.trace
                  if kind == "bus" and args[-1] is not None]
        self.assertEqual([e[1:] for e in writes[:6]],
                         [(33,1,2),(32,1,0),(33,2,0),(33,3,252),(32,2,0),(32,3,0)])
        self.assertEqual([e[1:] for e in writes[6:]],
                         [(32,1,i) for i in (8,24,56,120,248)] + [(33,1,3)])
        for a, b in zip(writes[6:], writes[7:]):
            self.assertGreaterEqual(b[0] - a[0], 10000)
            self.assertTrue(any(a[0] < e[0] < b[0] and e[1:] == ("bus",33,0,None)
                                for e in self.m.trace))

    def test_six_private_links_and_timing(self):
        self.build()
        for channel in (6, 1, 4, 2, 5, 3):
            self.refresh()
            self.m.trace.clear()
            stamp = self.s.exchange(channel, self.c.now(), 4)
            log = self.m.trace
            gates = [e for e in log if e[1] == "gate"]
            self.assertEqual([e[2:4] for e in gates],
                             [(False,True),(True,True),(False,True),(False,False),(False,True)])
            self.assertEqual(gates[1][4], tuple(i == channel for i in range(1,7)))
            writes = [e for e in log if e[1] == "bus" and e[4] is not None]
            self.assertEqual([e[2:] for e in writes],
                             [(33,1,3),(32,1,247+channel),(33,1,1),(33,1,3)])
            for first, second in zip(writes, writes[1:]):
                self.assertIn(("bus",first[2],1,None),
                              [e[1:] for e in log[log.index(first)+1:log.index(second)]])
            self.assertGreaterEqual(writes[2][0] - writes[1][0], 2)
            start, stop, rx = [e[0] for e in log if e[1] in ("start","stop","rx")]
            self.assertEqual((start-gates[1][0], stop-start, gates[2][0]-stop,
                              gates[3][0]-gates[2][0], stamp-rx), (15,348,9,15,0))
            self.assertFalse(any(e[1] == "bus" and gates[1][0] <= e[0] < rx for e in log))

    def test_every_bus_position(self):
        self.build(False)
        self.s.recover()
        self.refresh()
        self.run_link()
        ops = [e for e in self.m.trace if e[1] == "bus"]
        for n, op in enumerate(ops, 1):
            for error in ["nack","stuck","late"] + (["flip","missing"] if op[4] is None else []):
                with self.subTest(n=n, error=error):
                    self.build(False)
                    self.m.errors[n] = error
                    def scenario():
                        self.s.recover()
                        self.refresh()
                        self.run_link()
                    self.closed(scenario)
                    self.assertEqual(self.m.regs[U4][1], 2)

    def test_persistent_bus_loss(self):
        self.build()
        self.m.errors = dict.fromkeys(range(self.m.count+1,self.m.count+10),"stuck")
        self.closed(self.s.poll)

    def test_faults_and_explicit_recovery(self):
        for i in range(6):
            self.build()
            self.m.fault_mask = 1 << i
            self.closed(self.s.poll)
            self.assertEqual(self.s.faults, (i+1,))
            self.m.fault_mask = 0
            self.refresh()
            self.s.recover()
            self.assertEqual(self.s.faults, ())

    def test_fault_during_stagger(self):
        self.build(False)
        self.c.tick = lambda: setattr(self.m,"fault_mask", int(self.m.regs[U3][1] == 8))
        self.closed(self.s.recover)
        self.assertEqual(self.m.regs[U3][1], 8)

    def test_stuck_pins(self):
        for chip, bit in [(U3,1),(U3,128),(U4,1),(U4,2)]:
            self.build()
            self.m.stuck[chip] = bit
            self.closed(self.run_link)
            self.assertFalse(any(e[1] == "start" for e in self.m.trace))

    def test_bad_power(self):
        for report in (None, Power(-200000,True,True), Power(200000,True,True),
                       Power(0,False,True), Power(0,True,False)):
            self.build()
            self.m.power = report
            self.closed(self.run_link)

    def test_reset_power_and_idle_during_tx(self):
        for attr, value in (("epoch",1),("power",None),("tx_high",False)):
            self.build()
            def inject():
                if self.m.ticket and self.c.now() == self.m.stop + 3:
                    setattr(self.m,attr,value)
            self.c.tick = inject
            self.closed(self.run_link)
        self.build()
        self.s.reset()
        self.assertEqual(self.s.state, "locked")

    def test_missing_stop_despite_empty_fifo(self):
        self.build()
        self.m.no_stop = True
        self.closed(self.run_link)
        self.assertTrue(self.m.fifo_empty)
        self.build()
        self.m.shift_complete = lambda: (1, self.c.now())
        self.closed(self.run_link)

    def test_stale_early_missing_or_wrong_response(self):
        for delay in (None, 99, 3001, -1):
            self.build()
            self.m.delay = delay
            self.closed(self.run_link)
        for ticket, channel in ((0,6),(1,5)):
            self.build()
            self.m.response = lambda: ((ticket, channel, self.c.now())
                                       if self.c.now() >= self.m.stop+150 else None)
            self.closed(self.run_link)

    def test_invalid_requests_and_clock(self):
        for ch, offset in ((0,0),(7,0),(True,0),(1,1),(1,-100001),(1,-99000)):
            self.build()
            self.closed(lambda: self.s.exchange(ch,self.c.now()+offset))
        self.build()
        self.c.advance = lambda us: None
        self.closed(self.run_link)
        self.build()
        self.m.tx_high = False
        self.closed(self.run_link)


    def test_explicit_reset_mid_transmission(self):
        self.build()
        def inject():
            if self.m.ticket:
                self.c.tick = lambda: None
                self.s.reset()
        self.c.tick = inject
        self.closed(self.run_link)
        self.assertFalse(any(e[1] == "rx" for e in self.m.trace))

    def test_fault_during_receive_polled_after_blank(self):
        self.build()
        def inject():
            if not self.m.blank:
                self.m.fault_mask = 33
        self.c.tick = inject
        self.closed(self.run_link)
        self.assertEqual(self.s.faults, (1,6))
        self.assertTrue(any(e[1] == "rx" for e in self.m.trace))
