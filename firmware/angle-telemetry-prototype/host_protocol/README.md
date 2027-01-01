# Joint telemetry host tests

Python 3.12 passed the original seven independent reference tests locally. A separate Linux host with GCC 14.2.0 compiled and ran the C++ suite. The first run exposed an incorrect modular-counter assertion in the test, not a demonstrated implementation defect. After correcting that expectation and adding explicit backward/half-range and forward-wrap tests, all C++ tests passed normal, optimized and sanitizer builds, and all eight Python groups passed. See CLOUD_TEST_EVIDENCE.md. The Python model uses struct and binascii.crc_hqx and never imports the implementation.

Run from this directory with Python 3 and a C++17 host compiler with exceptions enabled.

```sh
python3 reference.py
g++ -std=c++17 -Wall -Wextra -Wpedantic tests.cpp -o telemetry_tests
./telemetry_tests
```

Clang users can substitute clang++ for g++. In an MSVC developer prompt use

```bat
cl /std:c++17 /EHsc /W4 tests.cpp /Fe:telemetry_tests.exe
telemetry_tests.exe
```

On this Windows host the Python command in PowerShell was

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" reference.py
```

The C++ checks remain active with NDEBUG. A failure prints the line and expression and exits with code 1. Run both suites independently. Neither needs a serial port or device.

## Wire contract

Exactly 15 bytes. All multibyte fields are unsigned little-endian.

| Offset | Bytes | Field |
|---|---:|---|
| 0 | 1 | Magic 0xA5 |
| 1 | 1 | Version 1 |
| 2 | 1 | Poll 1 or reply 2 |
| 3 | 1 | Joint 1 through 6 |
| 4 | 2 | Poll sequence echoed in reply |
| 6 | 4 | Acquisition attempt counter |
| 10 | 2 | Absolute angle 0 through 4095 |
| 12 | 1 | Valid 1, detected 2, weak 4, strong 8, reset 16. Upper three bits reserved and zero |
| 13 | 2 | CRC-16/CCITT-FALSE over bytes 0 through 12, polynomial 0x1021, initial 0xFFFF, no reflection, final XOR zero |

Poll bytes 6 through 12 must be zero. CRC check for ASCII 123456789 is 0x29B1. Golden poll and reply for joint 6 and sequence 0x1234 follow. The reply carries acquisition 0x89ABCDEF, angle 0xABC and healthy flags.

```text
A5 01 01 06 34 12 00 00 00 00 00 00 00 76 82
A5 01 02 06 34 12 EF CD AB 89 BC 0A 03 17 24
```

## Receiver behavior and changes

The local copy of telemetry.hpp adds a per-link high-water mark for poll and receive times. Previously a poll after a clock rollback could accept a reply dated before the previous sample. A regressed poll now clears the sample and its reply expires even if time catches up. A read before the last event returns empty. Supply monotonic milliseconds throughout. The const current() query does not record time or permanently erase an expired sample, so never rewind query time. Wire format and public calls are unchanged.

Each poll replaces the outstanding request. The first candidate consumes it. Every rejected receive clears the cached sample. A healthy first reply establishes a baseline. Reset takes precedence over health and establishes a new baseline. Only flags exactly 3 and a forward acquisition distance from 1 through 0x7FFFFFFF can then publish a sample. An advancing fault consumes that counter too. A repeated angle with a newer counter is allowed. Polling alone never extends sample life. Both response and sample ages must be strictly below 50 ms.

The timeout measures host time since receipt. A delayed first delivery of an unseen acquisition can still qualify because the frame has no acquisition timestamp. The sensor clears reset when it emits a reply, so a lost reset reply can leave the receiver on the old counter history. Sequence numbers repeat after 65536 polls. CRC detects transmission errors and cannot authenticate a sender or distinguish all replays. Counter ordering assumes gaps below half the counter range.

## Coverage

The eight executed Python groups cover

- Golden frames, decoded fields and standard CRC check.
- Null input, lengths 0 through 14 and 16 for both frames, and all 7650 nonzero single-byte XOR mutations including CRC bytes.
- All 6656 combinations of two frames, 13 body positions and 256 substituted values with recomputed CRC, including unchanged values. Accepted frames must round-trip.
- Sequence and acquisition wrap, duplicate, backward, half-range and largest forward distances, reset and recovery.
- Every flag byte, cache revocation and same-counter retry after faults or malformed flags.
- Response and sample ages 49 and 50 ms, polling without fresh data, backward poll and receive clocks.
- Wrong joint, wrong sequence, poll as reply, truncation, corrupt CRC, unsolicited second candidate and recovery.

The independently compiled and executed C++ suite exercises these areas against the header and additionally checks superseded polls, reads before the last event, signed angular wrap and half-turn, invalid constructor IDs, all six cabinet links, sensor poll filtering, startup, repeated polls, missing and out-of-range readings, absent magnet, weak, strong and combined faults, zero and maximum angle, restart after acquisition and recovery.

Wrap is injected through reply fields. No full 2^32 sensor loop, physical timing, transport, hardware or target build was tested.

The new high-watermark test independently checks 0x89ABCDF0 to 0 is a forward modular jump (0x76543210), backward-by-one and exactly half range are stale, and 0 to 0xFFFFFFFF is stale. Header unchanged. The frame still cannot prove sensor acquisition time or prevent all history/replay ambiguities.


