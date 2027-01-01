# Trial09 diagnostic angle node | editable prototype

**Default build is silent.** PA4 stays low and USART TX is disabled. Only the explicit combination of ALLOW_REPLY=1 and NODE_ID=1 through 6 includes an enabled reply path. These are compiler definitions. There is no field configuration command, EEPROM update, sensor programming, motor interface or safety function.

## Files and checks

- node.cpp contains the bare-metal ATtiny1604 adapter. core.inc contains the acquisition and link state machines.
- build.ps1 compiles and links the silent configuration and six opt-in variants, reports size and removes its temporary ELF. The local Arduino AVR GCC 7.3.0 package has device specs, header, startup and library for attiny1604. build.log shows 1656 bytes of text silent or 1776 enabled, 50 bytes BSS, zero initialized data. Stack use unmeasured.
- test.ps1 inserts the same core.inc into mock.cs and compiles it in memory with PowerShell 7 Add-Type. The array declarations differ by language. The C# mock runs the shared logic with virtual pins, timer and byte events. It does not emulate AVR instructions, integer promotions, peripheral side effects or wall time.
- crosscheck.py uses the neighboring ../host_protocol/reference.py as an independent decoder. Each wire fixture starts with its own receiver and specified watermark. mock.log and host.log record four decoded cases; host_protocol/reference.log records the independent Python tests. The original C++ host tests were read for expectations and golden vectors, not executed on this Windows target. A later independent Linux build corrected one test expectation and passed the C++ suite; see ../host_protocol/CLOUD_TEST_EVIDENCE.md. The host protocol candidate adds clock rollback handling without changing the wire layout.

Run in this directory with PowerShell 7. Use separate processes for the build and mock scripts so their temporary directory changes are local.

~~~powershell
pwsh -NoProfile -File .\build.ps1
pwsh -NoProfile -File .\test.ps1 | Tee-Object mock.log
$python="$env:LOCALAPPDATA\Programs\Python\Python312\python.exe"
& $python -B crosscheck.py
& $python -B ..\host_protocol\reference.py -v
~~~

## Board and register decisions

Checked Arm_Angle_Node_RevA_Trial09 pin_map.csv and ENGINEERING_NOTE.md including the superseding Trial09 section. See [Microchip ATtiny804/1604 DS40002028A](https://ww1.microchip.com/downloads/en/DeviceDoc/ATtiny804_1604-Data-Sheet-40002028A.pdf), Table 5-1, section 15.3.2, and chapters on clock control, TCA, USART and TWI. Also checked the installed iotn1604.h.

| U1 SOIC pin | Function | Firmware |
|---|---|---|
| 8 PB1, 9 PB0 | SDA, SCL | TWI0 master, external pulls, nominal 100 kHz before rise time |
| 11 PA1, 12 PA2 | TXD, RXD | PORTMUX.CTRLB bit 0 set for alternate USART0, TX latch high, RX input |
| 2 PA4 | Alternate XDIR net | GPIO output preloaded low. USART0.CTRLA RS485 off so firmware owns guard, hold and abort |
| 3 PA5 | PWR_OK from U5 | Digital input with falling edge flag polled, no ISR |
| 10 PA0 | UPDI | Untouched, no fuse writes |

This avoids the default XDIR conflict on PB0. U6 ANDs PA4 and PWR_OK to U3 THVD1400 tied DE and /RE. Existing R3/R4 pull direction and enable low during reset. R8/R9 pull TXD/RXD high. No direct MCU DE pin is assumed.

Assumed reset clock source OSC20M with 20 MHz fuse setting, protected divide-by-two for 10 MHz peripheral clock. TCA0 normal mode divide-by-eight gives 0.8 us ticks, wrap 52.4288 ms. USART0 normal asynchronous 8N1 BAUD=347 gives approximately 115274 baud. TWI0.MBAUD=45. Fuse, actual clock, oscillator tolerance, line rise time and all physical timings remain unverified.

## Acquisition

[ams AS5600 manufacturer datasheet, distributor-hosted copy](https://www.mouser.com/pdfdocs/AMS_AS5600_Datasheet_EN.PDF), I2C interface and Figures 21 and 23. Every nominal 5 ms under good power, address 0x36 write, pointer 0x0B only, repeated START read, STATUS then RAW ANGLE high and low, NACK and STOP. No configuration or OTP writes. DIR is grounded. The three-byte sequence and sample coherence across angle rollover still require hardware checks.

The foreground loop polls one step at a time. A 2 ms whole-attempt deadline covers address through bus idle. On NACK, bus error, arbitration loss or timeout, disable TWI and retry at the next period. Held lines count as failed attempts without starting a transfer. No forced bus pulses. Counter advances modulo 2^32 on every completed attempt including failure, never on poll. The reply snapshots the latest completed attempt. A later attempt can complete while that snapshot is in flight.

MD/ML/MH are STATUS bits 5/4/3. Only MD alone with a 12-bit raw value sets valid. All faults zero the angle. A failed transfer reports no magnet evidence, unlike a host mock supplied with magnet=true and a missing reading. V1 cannot distinguish total read failure from no magnet with no alarm bits.

## Link and fault states

15 bytes, multibyte fields little endian. A5 01, kind (1 poll or 2 reply), joint, sequence u16 echoed, acquisition u32, angle u16, flags u8, CRC u16. CRC-16/CCITT-FALSE over bytes 0..12, init FFFF, polynomial 1021, no reflection or final XOR. Poll bytes 6..12 must all be zero. Flags have weights 1 valid, 2 detected, 4 weak, 8 strong and 16 reset. The host accepts healthy flags 3 subject to freshness. No replay protection beyond host sequencing and freshness.

- Reset or observed idle power loss clears parser, count and angle, sets reset, stops TWI and disables RX until good power. First completed reply carries reset, including when acquired data is already good. Reset clears after local TX completion and hold. There is no delivery acknowledgement, so a lost first reply can hide a restart.
- Listen for A5 and collect 15 bytes. A 500 us byte gap or UART error discards a partial frame. Invalid candidates are dropped whole. Allow a gap before retry. Extra bytes during the quiet interval cancel a pending reply.
- After a valid addressed poll, wait at least 188 ticks from processing the last byte. Check power, RX idle and elapsed time again before direction assertion. Reject at 800 us or later. Disable reception, raise PA4, allow 16 us lead, feed on DRE, clear TXCIF after each write and wait for final TXCIF plus 10.4 us before dropping PA4. Nominal serialization is about 1.30 ms.
- At 2.8 ms from processing the last poll byte, an unfinished transmission drops PA4 and locks out until MCU reset. Observed power interruption during drive also locks out. A fault can truncate a frame. The external gate acts independently. Deadlines assume a running timer and continuous foreground service. They cannot bound a CPU stall. No watchdog or brownout fuse behavior is assumed.

No flash, energized test, CAD change or hardware release. Open checks include power ramps and dips, reset defaults, stuck bus recovery, UART errors, final stop and direction turnaround at both endpoints, false starts on THVD1400 handover, cabinet window and cable measurements. No angular accuracy, physical timing or safety claim.

Independent project-staged rerun: all seven AVR compile/link configurations, mock groups, and four independent frame cross-checks passed. The initial seven host reference groups passed; all eight now pass after adding an independent counter-wrap case. No C++17 host compiler was available in the checked Windows locations. C++17 host tests later passed on an independent Linux host after correcting one test expectation. These checks are compile and simulated protocol tests only; no flashing, connected hardware operation, actuator firmware or physical safety qualification.



