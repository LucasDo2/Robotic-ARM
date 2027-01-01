# 6-DOF Robotic ARM

A modular six-degree-of-freedom robotic arm designed by [Lucas Do](https://github.com/LucasDo2) around reusable cycloidal reduction stages, FRC-style mechanical hardware, and a spring-loaded compliant roller gripper.

**Status: editable engineering prototype.** The original mechanical design is preserved. The December 2026 and January 2027 integrations add digitally checked actuator packaging, revised reducer and mount geometry, low-voltage electrical distribution, wiring documentation, and host-only functional input validation alongside a mock-only ESP32-S3 firmware prototype. No physical load, powered motion, brake, or safety qualification is claimed.

[Original B1 Onshape CAD (historical; access may be restricted)](https://cad.onshape.com/documents/60e6859718664aa3485f638b/w/4dbe956d3237baf7438a4cc8/e/01f9e1ce06f69b4adf0fb255) | [Original project journal](https://forge.hackclub.com/projects/1393) | [Engineering log](docs/ENGINEERING_LOG.md)

![Actual 1,028-occurrence offline neutral CAD checkpoint](docs/images/Arm_Integrated_Neutral_Trial120.jpg)

*Actual independently reopened Trial120 neutral CAD rendering, not a physical build. All 1,028 named single solids reimported valid; 269 unique repeated near-pairs and 24 fixture comparisons clear. Five other reducer stages passed 2,210 sampled ideal local comparisons. [Earlier 977-occurrence view](docs/images/Arm_Integrated_Neutral_Trial109.jpg) and [stationary electronics enclosure visualization](docs/images/Integrated_Trial08_cover.png) remain available. Coupled motion, cable routing, retention, strength and physical validation remain open. No incorporation into original Onshape; eventual verified export must use a separate assembly copy.*

## Mechanical architecture

- Rotating base: 15T/30T HTD belt stage and modular cycloidal reduction, original design approximately 20:1.
- Shoulder: original modular reduction design approximately 100:1; current cost-down NEMA23 motor/external-driver candidate, registered spacer and D-shaft coupling; exact total reduction and load qualification remain open.
- Elbow: original approximately 80:1 reduction; physical joint ratio and calibration remain to be verified.
- Wrist: independent bevel transmissions, retaining the original mechanical architecture.
- Gripper: spring-loaded compliant rollers with a separate N20 gearmotor.

The original design uses REV MaxSpline and hex hardware, bearings, HTD pulleys and belts, and lightweighted primarily printable mechanical components. See the [original design README before this integration](https://github.com/LucasDo2/Robotic-ARM/blob/e288ea37b76c6ee00beff38c2f138d4d35da333a/README.md).

## Editable source and evidence

| Area | Files |
|---|---|
| Original mechanical baseline | [CAD source index](CAD/README.md), [downloadable B1 STEP archive](CAD/baseline/Robotic_ARM_B1_Original_Visible.step.zip) |
| Updated Onshape CAD and portable export | [Pending verification and handoff status](CAD/README.md#updated-assembly--pending-verified-transfer); the final archive is not published yet. |
| Historical pre-budget mechanical integration | [full pre-budget Trial15 neutral assembly (STEP ZIP)](CAD/integration/Robotic_ARM_B1_Integrated_Prototype_Trial15.step.zip), [CAD integration reports](CAD/integration/) |
| Hardware procurement | [Baseline mechanical BOM](hardware/BOM_original_inventory.csv), [procurement quantities and cut list](hardware/BOM_Procurement_Candidates.csv), [fastener audit](hardware/FASTENER_AUDIT.md) |
| Electrical design | [Candidate electronics BOM](electronics/BOM_candidates.csv), [cost-down BOM screen](electronics/BUDGET_COST_DOWN.md), [current 60 board-to-board design connections](electronics/ACTIVE_WIRING_INDEX.md), [historical 165-connection schedule](electronics/Wiring_schedule.csv), [engineering rationale](electronics/Rationale.md) |
| Editable PCB | [Active six-axis command interface Rev B Trial06](electronics/pcb/Arm_Command_Interface_RevB_Trial06/) — routed, native checks passed; [ESP32-S3 carrier Rev A Trial12](electronics/pcb/Arm_ESP_Carrier_RevA_Trial12/) — 93-pin audit including diagnostic link; [historical Trial06](electronics/pcb/Arm_ESP_Carrier_RevA_Trial06/); [18-channel field feedback Rev A Trial08](electronics/pcb/Arm_Field_Input_RevA_Trial08/) — 370 pins and separated domains digitally verified; [local joint-angle node Rev A Trial09](electronics/pcb/Arm_Angle_Node_RevA_Trial09/) — 89-pin audit; [six-channel cabinet diagnostic PCB Trial13](electronics/pcb/Arm_Cabinet_Angle_Link_RevA_Trial13/) — 388 pins verified; [historical Trial04](electronics/pcb/Arm_Angle_Node_RevA_Trial04/); [earlier Trial03](electronics/pcb/Arm_Angle_Node_RevA_Trial03/); [historical passive patch Rev A](electronics/pcb/Arm_IO_Patch_RevA/) |
| Firmware | [ESP32-S3 mock-only firmware and tests](firmware/arm-s3/) and [six-axis host timing planner](firmware/six-axis-host/) — deterministic simulated pulse tests passed; [six-channel diagnostic link host reference](firmware/angle-link-host/) — 14 tests and 568 injected I²C fault cases; no actuator output |
| Journal | [Original journal](https://forge.hackclub.com/projects/1393), [engineering integration log](docs/ENGINEERING_LOG.md), [baseline inspection](docs/JOURNAL.md) |
| Attribution | [Credits and status](docs/CREDITS.md) |

The historical passive PCB's KiCad checks: zero ERC findings, zero board DRC findings, zero unconnected items, zero schematic/PCB parity findings. This board is a low-voltage passive patch panel; active signal drivers, isolation, motor power, brakes and independent stop hardware are external. The firmware currently uses a mock HAL; physical motion is disabled until a verified hardware configuration and safety qualification exist.

The new ESP32-S3 DevKit carrier Rev A Trial06 has 20 named functional nets, 198 tracks and 8 vias, and all 85/85 checked pin mappings match. Native digital ERC, DRC, unconnected and parity checks reported zero findings; it is not an independent stop or hardware release.

The field feedback PCB Rev A Trial08 covers eighteen NC home/min/max inputs and one raw field-rail-present diagnostic, with 370 matching schematic/PCB pin assignments and zero reported native ERC/DRC/unconnected/parity findings. Its 24 V field and 3.3 V logic copper domains are separated by a conservative 4.4 mm gap; this is not system-level safety or isolation certification. Continuous joint-angle feedback, independent stopping and gravity retention remain separate qualification gates.

The local diagnostic joint-angle node Rev A Trial04 is a 35 × 35 mm, two-layer editable KiCad candidate with AS5600/ATtiny1604, a point-to-point RS-485 interface and power-validity gating. Its 14 functional nets, 208 tracks, 14 vias, two filled returns and 81/81 pin assignments pass the reported native ERC, DRC, unconnected and schematic-parity checks. Trial04 moved both JST PH headers to the back for outward service while preserving all copper/pad geometry; twelve sampled neutral clearances passed. Its [six-axis candidate BOM](electronics/pcb/Arm_Angle_Node_RevA_Trial04/BOM_6_Axes_Prototype.csv) totals $68.64 for board components, mating contacts and candidate magnets, excluding bare-board fabrication, wiring, cabinet, mounting, shipping and taxes. Sensor mounting, cable integrity, regulator transients, magnet alignment, controller-side selection and hardware tests remain open. This is not safety-rated feedback or a fabrication/operational release.

The current active Rev B Trial06 interface adds six logic-gated STEP/DIR pairs and 12 open-drain sinks, with 54 functional nets, 646 track segments, 58 vias, and two filled ground planes. All reported native ERC, DRC, unconnected and parity findings are zero; the independent map matches 258/258 pins. It is a functional command interface, not an independent stop or brake system, and must not be energized before integration and qualification. The updated cost-down mechanical assembly remains under offline digital verification; the official updated mechanical CAD will be linked/exported from Onshape after the transfer is verified. Earlier mechanical ZIPs are historical development evidence, not the final Onshape design.

### Current diagnostic-link PCB prototype revisions (AI-assisted)

The latest editable electronics candidates use independent six-channel angle feedback over RS-485, not safety-rated position or motion control. The local Trial09 node and cabinet Trial13 insert two pulse-proof-series 10 Ω resistors per physical link endpoint, retaining their 120 Ω termination and TVS on the cable side; the carrier Trial12 adds a separate eight-pin ESP32-S3 diagnostic connector. The earlier Trial04 node, Trial06 carrier and any prior cabinet layouts are historical. All three revised source packages independently passed native KiCad electrical rules, board rules, unconnected-item and schematic-parity checks again on their reviewed copies (89 + 93 + 388 = **570 verified pin assignments**). The cabinet selector also passed 8,192 static Boolean cases; the host reference remains simulated. Actual surge residuals, wiring, temperature, sensor accuracy and hardware motion remain untested.

The [updated diagnostic prototype component and mating-hardware BOM](electronics/pcb/Arm_Cabinet_Angle_Link_RevA_Trial13/Combined_Trial13_Trial09_Carrier_Additions_BOM.csv) is **$87.55** from the prior supplier price snapshots, including six nodes, one cabinet diagnostic board, added carrier connector, and candidate magnets. It excludes bare-board fabrication, the remainder of the carrier and arm, wiring, enclosure, assembly, shipping and taxes; it is not a $315 complete-arm solution or a current vendor quote. No purchase or hardware release was made.

## Diagnostic firmware prototype

The [editable diagnostic angle node](firmware/angle-telemetry-prototype/attiny1604/) and [portable host protocol candidate](firmware/angle-telemetry-prototype/host_protocol/) are development sources, not actuator firmware. All seven exact-device AVR configurations compile/link; mock and independent Python protocol tests pass. Transmission is disabled by default. An independent C++17 host test suite passed after correcting a modular-counter test expectation, with eight Python groups and normal/optimized/address-and-undefined-behavior sanitizer builds. [Test evidence](firmware/angle-telemetry-prototype/host_protocol/CLOUD_TEST_EVIDENCE.md). Hardware timing and behavior remain unverified. See [engineering log section 16](docs/ENGINEERING_LOG.md#16-calibrated-diagnostic-telemetry-candidate-and-exact-mechanical-fit-screen-2026-12-31-ai-assisted-digital-development) for test scope and open mechanical clearance work.

## Current local mechanical development (1 January 2027)

The updated Onshape export is still pending; the following are local digital milestones and actual CAD visualizations, not a final mechanical archive or physical qualification.

- [Matched wrist differential prototype](docs/ENGINEERING_LOG.md#21-matched-wrist-bevel-prototype-with-preserved-mounting-regions-2027-01-01-ai-assisted-digital-development): 50 exact nominal assembly tests with no positive overlap; positive drive and bearing retention, assembly sequence, and travel remain unresolved.
- [Six-bearing gripper retention](docs/ENGINEERING_LOG.md#22-six-bearing-gripper-indexed-retainers-and-solid-transfer-correction-2027-01-01-ai-assisted-digital-development): 22 named valid reimported solids, 90 exact nominal interference comparisons clear; the revised plate explicitly changes internal relief material.
- [J3 elbow sensor mounting](docs/ENGINEERING_LOG.md#23-j3-stationary-encoder-bridge-with-cross-bolted-tenons-2027-01-01-ai-assisted-digital-development): 101 independently reopened valid named occurrences, 241 exact nominal fit comparisons clear. Split collar, positive bridge fasteners and sensor package are represented, with static tool envelopes checked separately; physical collar capture, stiffness, wiring and full travel remain open.

- [Merged neutral local model](docs/ENGINEERING_LOG.md#26-integrated-neutral-arm-development-snapshot-2027-01-01-ai-assisted-digital-development): 883 unique valid reimported solids, 1,021 targeted exact neutral comparisons clear (old-old pairs not retested).
- [J6 optical feedback candidate](docs/ENGINEERING_LOG.md#27-j6-radial-optical-feedback-mount-2027-01-01-ai-assisted-digital-development): 12 valid reimported solids and 107 exact neutral comparisons clear; actual reference and parent retention remain unqualified.
- [J5 magnetic target bridge](docs/ENGINEERING_LOG.md#28-j5-magnetic-target-bridge-and-stationary-return-2027-01-01-ai-assisted-digital-development): 82 valid reopened solids and 162 exact nominal fit comparisons clear; stationary rail retention and actual travel/field remain open.

See [project journal with actual CAD images](docs/JOURNAL.md). The [current wiring index](electronics/ACTIVE_WIRING_INDEX.md) records 60 native board-to-board matched conductors, 54 additional prospective driver/motor conductors and 17 concept-only inhibit/alarm reservations (131 partial rows). It is not a complete or commissioned wiring harness; do not combine it with obsolete integrated-motor wiring.

## Validation status

Original visible assembly: 91 STEP product records, 394 assembly usage relationships, and 541 solids in the independent import. Seven imported leaf occurrences were flagged; translator findings require investigation.

The complete Trial15 neutral assembly and source are downloadable above. Native reimport: 625 leaves / 661 solids, nine validity flags; 25 individually valid cable envelopes, with 121 static volume overlaps requiring interpretation or redesign. Full assembled joint travel and physical testing remain pending. This snapshot uses integrated closed-loop motor candidates that exceed the revised cost cap; a lower-cost architecture is required. The base mount, 300mm belt envelope, shaft adapter, and revised shoulder spacer are neutral-fit candidates, not released load-rated parts.

Lucas created the original mechanical concept and CAD; subsequent completion and review were AI-assisted. No fabricated build hours or physical results are inferred from the digital design.
