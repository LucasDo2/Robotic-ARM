# Protected low-voltage source candidate — 1 January 2027

**Conceptual design and endpoint assignment only. No wiring, purchase, energized test or independent safety qualification.** This records 12 previously unassigned native supply pins with electrical-domain assignments. Actual terminals, protection rating/coordination, physical routes and installation remain to be verified. Do not use this as instructions to connect mains power.

## Chosen reference architecture (provisional)

The modeled external cabinet already has dedicated HDR-30-24 and HDR-15-5 package envelopes on the separate mains-bay rail. Retain those existing candidates instead of substituting three new AC supplies without a cabinet or cost review. Use the 24 V field source independently of motor power and 5 V logic; use a qualified 5 V to 3.3 V step-down with independent overvoltage/misconnection protection. This is not a safety-rated isolation or stop circuit.

| Design identifier | Candidate | Rating / source |
|---|---|---|
| PS24F | Mean Well HDR-30-24, existing field supply envelope | 24 V, 1.5 A nominal; [manufacturer installation data](https://www.meanwell.com/Upload/PDF/HDR%20DIN%20rail%20power%20supply.pdf). Keep isolated field return. |
| PS5 | Mean Well HDR-15-5, existing logic supply envelope | 5 V, 2.4 A, 12 W; [manufacturer spec](https://www.meanwell.com/Upload/PDF/HDR-15/HDR-15-SPEC.PDF#page=2). |
| PS33 | Pololu #2857 D24V22F3 low-voltage buck candidate | 3.3 V output; input 4–36 V subject to dropout; typical current and 85–95% efficiency depend on input, thermal and load. [Manufacturer detail](https://www.pololu.com/product/2857). Not yet modeled/mounted or protected. |

PS5 and PS33 share the intended logic reference; native cabinet J100.2 already matches carrier GND. FIELD_0V remains separate from this domain and the motor distribution. Do not assume field isolation from labels alone: verify all connections and hardware. USB and external 3.3 V remain mutually exclusive.

[Provisional 12-pin source mapping](Power_Source_Candidate.csv) uses exact native pin numbering from the original 200-position inventory plus the connector families corrected by the [keying revision](CONNECTOR_KEYING_REVISION.md). Logical branch identifiers are F1 carrier 3.3 V, F2 command 3.3 V, F3 command 5 V, F4 cabinet 5 V and F5 field 24 V. These are **placeholders for separately coordinated protected branches**, not approved fuse sizes; final fault current, inrush, conductor/contact ampacity, temperature, interrupt rating and power-supply current-limit behavior are unknown. Field GH contacts use appropriately rated thin signal wire; do not force a large feeder into that housing.

## Illustrative current and power allocation

- The 18 switch input network plus rail diagnostic was estimated at about 65.6 mA nominal and 74.1 mA at 26.4 V. PS24F rating does not validate branch current limiting or fault protection. Keep the field branch independent.
- Command 5 V candidate simultaneous load estimate 0.219 A; future ENA reserve 0.096 A. Cabinet 5 V allocation 0.600 A, with upper six-switch current-limit screening 0.900 A. These are source estimates, not measured loads.
- Illustrative **total 3.3 V allocation 1.0 A**, not a measured aggregate demand or a selected fuse rating. ESP32-S3 supply must meet its vendor minimum recommended capability (including transient response) and all other 3.3 V loads. At a 4.90 V source and conservative assumed efficiency 0.85, a 1 A load requires 3.3/(4.90×0.85) = 0.792 A from PS5. Nominal 5 V sum 0.219+0.096+0.600+0.792 = 1.707 A; high diagnostic screen 2.007 A. The 2.4 A nameplate margin is about 0.69/0.39 A before unquantified transients, auxiliary loads, temperature and wiring. At 1.5 A 3.3 V load, the high screen rises to about 2.40 A before reserves; do not assume there is spare capacity. Confirm regulator dropout, ripple, transient and 3.3 V overvoltage protection, cable voltage drop, source sequencing, and physical access.
- Cabinet 5 V actual source minimum, contact/fuse drop and branch protection require a measured voltage-margin review; the 0.6 A allocation is not evidence of physical supply sufficiency. Maintain independent stop and retained-load protection; no energization or brake release from this plan.

## Receiving-rail supervision and service power gate

The provisional #2857's PG signal is advisory only. The [Pololu product documentation](https://www.pololu.com/product/2857#description) gives approximately 90% rising and 85% falling thresholds, corresponding to 2.97 V and 2.805 V at a nominal 3.3 V. Both are below the [ESP32-S3-WROOM module recommended 3.0–3.6 V supply range (Table 6-2)](https://documentation.espressif.com/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf#page=27), before contact and conductor voltage drop. PG does not independently detect overvoltage. Do not use the raw flag as an indication of a valid MCU supply or as a motion permit. A later design requires independent appropriately rated receiving-rail undervoltage/overvoltage supervision and inhibited startup, brownout, loss-of-feedback and recovery states; thresholds require actual tolerance, load-step and wiring analysis. This does not replace independent physical stop or load retention.

The [exact ESP32-S3-DevKitC-1 v1.1 guide](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html#power-supply-options) separates USB, external 5 V and external 3.3 V as mutually exclusive supply modes. A future cabinet service design must enforce that separation; do not assume USB debugging and externally supplied 3.3 V can coexist. Pin and module revisions must be locked before selecting hardware; the mock N8 firmware build is not an operational N16R8 qualification. The quoted 2.6 A typical regulator current is specified at 24 V input, not for the shared 5 V source; the candidate is currently listed as rationed, $26.95 before shipping, and delivery is unverified. None of these observations imply an actual hardware fault or released protection circuit.

## Remaining reservations

- Command Trial06 J302 pins 1/2 form a provisional 3.3 V functional dry-contact permit input, not a safety circuit. Keep open and do not jumper or inject external voltage. Actual isolated contact, interface, wetting and startup behavior unqualified.
- Carrier J303 pins 1–4 are GPIO1, 2, 18, 21 conditioned diagnostic inputs; pins 5–6 are GND. Leave remote unassigned pending qualified isolation and alarm receiver.
- Six Trial09 J2 three-position UPDI service headers: target 3V3 sense, GND, UPDI. One removable service tool is possible; tool, backfeed prevention and actual configuration unverified. No 3.3 V field feed from this service connection.
- The prior 200 native positions remain the historical electrical coverage baseline (162 previously mapped, 38 reserved/unassigned). This new table gives provisional conceptual destinations for 12 power positions, leaving 26 permit/diagnostic/service reservations, but does not convert any physical wires or terminals to verified installed matches. It does not claim a complete loom.

Existing $855.17 gross/$459.75 conditional cash partial basket remains incomplete. The Pololu candidate's indexed manufacturer price is $26.95, not included in that basket. Existing modeled HDR supplies, 3.3 V protection, terminations, hardware and fabrication need verified quantities/prices; no final cost or purchase authorized.
