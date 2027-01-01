# Trial08 field inputs • offline diagnostic model

For review only. Synthetic observations in, diagnostic reports out. No I²C, device access, actuator code, stop function, gravity protection, or hardware qualification. A cleared diagnostic request conveys no permission to move.

## Reference

[LucasDo2/Robotic-ARM at d03caf0](https://github.com/LucasDo2/Robotic-ARM/tree/d03caf06105f26ebbb7ef70075e24397028d39f2)

- electronics/Field_Switch_Wiring_Candidate.csv and FIELD_SWITCH_CANDIDATE.md under electronics describe prospective NC contacts. The 18 return rows agree with electronics/pcb/Arm_Field_Input_RevA_Trial08/pin_map.csv.
- electronics/ACTIVE_WIRING_INDEX.md distinguishes field GPIO16/17 from angle diagnostics GPIO39/41. Address alone cannot identify a device across buses.
- firmware/arm-s3/main/controller.hpp and controller.cpp use Inputs.valid, low, high and home. The mock trips on limits and interprets HOME by state. This isolated observer neither constructs Inputs nor interprets an expected homing event.

| Field device | GPA0–2 | GPA3–5 | GPB0–2 | GPB3 |
|---|---|---|---|---|
| U1 0x20 | axis 1 | axis 2 | axis 3 | ignored |
| U2 0x21 | axis 4 | axis 5 | axis 6 | raw rail present when low |

Each triplet is HOME, MIN, MAX in ascending bit order. GPA6–7 and GPB4–7 are ignored. Low means closed. High means open, which cannot distinguish contact actuation from a broken wire. A low reading cannot exclude a short or welded contact. Raw rail indication does not measure voltage quality.

## Run locally

Use Python 3.10+ with the standard library from this directory.

```sh
python -B test_field_inputs.py
```

Example with arbitrary test ticks and sample counts, unrelated to machine timing.

```python
from field_inputs import Bus, Observer, Read, Status

observer = Observer(max_age=5, samples=3)
for n in range(1, 4):
    u1 = Read(Bus.FIELD, 0x20, n, n, Status.OK, bytes(2))
    u2 = Read(Bus.FIELD, 0x21, n, n, Status.OK, bytes(2))
    report = observer.acquire(n, u1, u2)
assert report.diagnostic_requested
assert observer.acknowledge(3).valid  # simulated manual event
assert observer.poll(9).reason == "stale"
```

## Contract

1. Serialize calls. Submit one ordered pair per attempt. Use None for a missing device. Each Read carries its source, shared nonnegative strictly increasing integer acquisition ID, capture tick, status and exactly two bytes. IDs never wrap within an observer. Even failed submissions consume all observed IDs up to the largest supplied. Equal bytes on distinct real samples are allowed. A source that relabels cached bytes with new IDs and ticks cannot be detected.
2. Ticks are unsigned 32-bit values from one monotonic clock. U1 must follow the previous coherent U2 strictly. U2 may share U1's tick. Both must be at most max_age ticks old, including acquisition skew. Age equal to the bound passes. This models sequential reads, without simultaneous capture guarantees. Keep successive clock observations and successive coherent acquisitions less than half a counter cycle apart. Longer outages require a new observer and startup qualification. A full unseen wrap is ambiguous.
3. Call poll(now) to detect expiry during silence. Reports are immutable snapshots, with no background timer. A fresh pair after expiry starts a new clean run at one even if no poll occurred. Resubmitting a pair is a replay fault. Time checks alone never add samples.
4. The observer starts with a diagnostic request. Any transport, source, chronology or rail fault discards switch observations. Pass diagnostic_fault=True to inject an additional fault on an attempt. An open contact immediately resets the clean run and requests diagnostics while preserving raw masks. Bit 0 is axis 1 through bit 5 for axis 6. A set home_stable_mask bit means that axis has shown the current HOME value for the configured consecutive sample count. No homing event is inferred.
5. For this all-closed test scenario every open contact including HOME prevents qualification. After the configured number of consecutive clean pairs, only an explicit acknowledge(now) event clears the request. Early events are discarded. No automatic restart or command exists. Reason describes the current observation, not a history of faults. A valid report indicates only that this test sequence qualified.

Tests cover all 32 individual bit positions, combined opens, each device's error paths, duplicate addresses on the angle bus, stale and future samples, ordering, counter wrap, missed polling, startup, manual recovery and HOME chatter. They do not validate physical polarity, bus identity, actual timing, contact placement or controller behavior.
