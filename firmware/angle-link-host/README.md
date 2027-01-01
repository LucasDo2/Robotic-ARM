# Six-channel cabinet diagnostic sequencer

Host simulation only. Python 3.12.10 standard library. No hardware access, serial
port, network, framing, motion authority or electrical qualification.

## Reproduce

Run in PowerShell from this directory.

```powershell
python -B -m unittest discover -s . -v
```

Expected result is 14 passing tests. One test walks startup and a four-symbol
channel 6 exchange, injecting NACK, stuck and late completion at each of 120
bus operations, plus flipped and missing data at each of 104 reads (568 cases).
Other tests exercise retained latches, all six private driver selections,
stagger, active-low faults, resets, power validity, idle, shift completion,
clock failure, response provenance and timing. All times are virtual.

## Interface and assumptions

The three inputs were ENGINEERING_NOTE.md (headed Trial02 inside Trial08),
pin_map.csv and Native_Pin_Logic_Audit.json. The audit is static. Timing
candidates from the note remain provisional.

ESP32-S3 DevKitC-1 v1.1 GPIO numbers are constants only. Dedicated diagnostic
SDA/SCL 39/41 at nominal 100 kHz, TX_REQUEST 47, RX_BLANK_REQUEST 42,
UART TX/RX 40/48. No use of field bus 16/17. U3 0x20 P0..2 select one
of six separate PHYs by channel minus one. P3..7 enable branches 1..5.
U4 0x21 P0 enables branch 6, P1 inhibits TX, P2..7 report faults 1..6.

Use one synchronous owner. From this folder, a minimal example is

```python
from mock_io import Cabinet, VirtualClock
from sequencer import Power, Sequencer

clock = VirtualClock()
io = Cabinet(clock)
link = Sequencer(io, clock)
link.recover()
io.power = Power(clock.now(), True, True)
stamp = link.exchange(3, issued=clock.now(), symbols=4)
link.poll()
```

Power is an externally supplied synthetic report for logic and branch rails.
Refresh it only with a new observation. No extra sense pin is assumed.
Call poll while idle. Checks occur on calls and during simulated operations,
with no background monitor. recover explicitly preloads U4=2 and U3=0,
clears polarity inversion, configures U4=0xFC and U3=0, then staggers enables.
Every exchange verifies inhibit before address change, waits at least 2 us,
checks TX idle and verifies release before requesting TX. It waits 15 us,
requires the current transfer's final stop event, holds high for 9 us
(rounded up at 115200 baud), drops request and waits 15 us before listening.
The selector stays fixed. After reception it blanks, restores inhibit and
polls faults. No I2C traffic runs inside a normal receive window.

Model choices include 8N1, 1..64 symbols, 10 ms stagger, 350 us per normal
bus operation, 2 ms transaction limit, 100 ms maximum power and request age
through completion, 100 us shift timeout margin, and a response event
100..3000 us after stop (default 150 us). Event tickets and timestamps
are simulator metadata. The mock assumes zero scheduling jitter, bounded
register calls raising OSError on failure, instantaneous direct gates and
status samples, and a clock advancing exactly as requested. No waveform,
real driver blocking, hardware latch-off recovery or endpoint behavior is proven.

A trip raises Trip or an I/O exception, drops request and blanks directly,
locks further operations and attempts one U4=2 write. An unavailable bus
can leave inhibit and branch power unchanged. U3 is deliberately untouched
during cleanup, so branches 1..5 can remain enabled. Check faults and resolve
the cause before explicit recover. There is no automatic restart.


