# 6-DOF Robotic ARM

A modular six-degree-of-freedom robotic arm designed by [Lucas Do](https://github.com/LucasDo2) around reusable cycloidal reduction stages, FRC-style mechanical hardware, and a spring-loaded compliant roller gripper. Subsequent component integration, electronics, code, analysis and documentation were AI-assisted.

**Status: digital engineering prototype, not a build release.** Original Onshape CAD remains unmodified. The owner has deferred incorporation of the revised offline model; any future transfer requires a separate copy and verification. Neither a functioning physical arm nor a qualified load, motion, electrical, or safety system is claimed.

[Original B1 Onshape CAD (historical; access may be restricted)](https://cad.onshape.com/documents/60e6859718664aa3485f638b/w/4dbe956d3237baf7438a4cc8/e/01f9e1ce06f69b4adf0fb255) · [Original Forge project journal](https://forge.hackclub.com/projects/1393) · [Illustrated development journal](docs/JOURNAL.md) · [Engineering rationale and verification](docs/ENGINEERING_LOG.md)

![Actual offline neutral CAD checkpoint, Trial148](docs/images/Arm_Integrated_Neutral_Trial148.jpg)

*Actual rendering from the independently reopened 1,042-occurrence Trial148 assembly, not a photograph. The current offline review model includes the conditional keyed wrist thrust liners and preserves the earlier J5 anchor features. [CAD evidence](CAD/README.md) and [engineering log](docs/ENGINEERING_LOG.md).*

## Mechanical architecture

- **Base:** original 15T/30T HTD belt stage and modular cycloidal reduction (original design about 20:1).
- **Shoulder:** modular reduction (original design about 100:1), NEMA23 with separate driver candidate, registered spacer and D-shaft coupling. Actual load/holding qualification remains open.
- **Elbow:** original about 80:1 reduction, independent stationary sensor and detachable fork-retention development.
- **Wrist:** independent bevel transmissions with recovered/matched gears and verified local drive-dog candidates; the keyed thrust liner/keeper candidates pass nominal digital integration; actual thrust loading, axial retention and full motion remain unqualified.
- **Gripper:** spring-loaded compliant rollers and a separate N20 gearmotor.

The original design uses REV MaxSpline and hex hardware, bearings, HTD pulleys and belts, and lightweighted primarily printable mechanical components. See the [original design README](https://github.com/LucasDo2/Robotic-ARM/blob/e288ea37b76c6ee00beff38c2f138d4d35da333a/README.md) for the author's initial narrative.

## Source files and evidence

| Area | Editable files and verification |
|---|---|
| Original mechanical CAD | [CAD source index](CAD/README.md) · [B1 visible STEP archive](CAD/baseline/Robotic_ARM_B1_Original_Visible.step.zip) · [historical Trial15 neutral STEP archive](CAD/integration/Robotic_ARM_B1_Integrated_Prototype_Trial15.step.zip). STEP is editable geometry, not the original parametric feature tree. |
| Updated mechanical CAD | Latest offline review checkpoint Trial148 (1,042 valid named solids) and separate 735-solid cabinet are prepared for owner-only review; exact evidence in [CAD index](CAD/README.md). Official updated Onshape model and export intentionally deferred by owner; do not represent the earlier archives as latest CAD. |
| Mechanical materials | [Original inventory](hardware/BOM_original_inventory.csv) · [Procurement candidates and cut list](hardware/BOM_Procurement_Candidates.csv) · [Fastener audit](hardware/FASTENER_AUDIT.md) |
| Budget | [Current partial purchasing reconciliation](electronics/Arm_budget.md) · [Historical line-item ledger](electronics/Arm_reconciliation.csv) · [Connector revision delta](electronics/CONNECTOR_KEYING_REVISION.md#candidate-mating-materials-and-price-snapshot). |
| Electrical design | [Candidate BOM](electronics/BOM_candidates.csv) · [Current wiring index](electronics/ACTIVE_WIRING_INDEX.md) · [Native 200-position coverage table](electronics/Native_Connector_Endpoint_Coverage.csv) · [Rationale](electronics/Rationale.md) |
| Editable PCB sources | [Latest connector-keyed KiCad candidate archive](electronics/pcb/Arm_Connector_Keying_Digital_Development_2027-01-01.zip) (carrier Trial14H, field Trial10I, cabinet Trial14) · [Keying revision and 851-pin verification](electronics/CONNECTOR_KEYING_REVISION.md) · [Command interface Rev B Trial06](electronics/pcb/Arm_Command_Interface_RevB_Trial06/) · [Angle node Rev A Trial09](electronics/pcb/Arm_Angle_Node_RevA_Trial09/) · [Prior board revisions](electronics/pcb/). Archive contains actual native schematic, PCB, project/support files and verification records. |
| Firmware | [ESP32-S3 mock-only firmware](firmware/arm-s3/) · [Six-axis timing planner](firmware/six-axis-host/) · [Diagnostic protocol host tests](firmware/angle-link-host/) · [ATtiny telemetry prototype](firmware/angle-telemetry-prototype/) · [Field input host model](firmware/field-input-host/) · [Installed-axis identity tests](firmware/axis-identity-host/) · [HOME reference host checks](firmware/home-reference-host/). |
| Journal & attribution | [Illustrated journal and project-owner time accounting](docs/JOURNAL.md) · [Detailed engineering log](docs/ENGINEERING_LOG.md) · [Credits](docs/CREDITS.md) |

## Budget and sourcing

The $315 gross budget is not achievable with the current component choices and known constraints. The historical purchasing reconciliation is $850.92 gross and $455.50 conditional new spending; the later connector-keying change makes the current **conditional partial estimate $855.17 gross / $459.75 new cash**, including $395.42 of replacement value for owner-supplied bearings, shafts, belts, gears and pulleys. This is a partial price snapshot, not a quote or full purchasing list. Additional board fabrication, required safety components, custom parts, wire, tooling, shipping and tax are unpriced. No purchase or fabrication is authorized. Refer to the [budget reconciliation](electronics/Arm_budget.md).

## Digital validation status

[Digital handoff checklist and remaining release gates](docs/DIGITAL_HANDOFF_CHECKLIST.md) consolidates verified results, design reservations and the requirements for physical qualification.

- The original visible B1 baseline and prior local CAD snapshots are preserved. The [CAD index](CAD/README.md) documents independent native export/reimport counts, exact targeted interference comparisons, inheritance and limitations. Later local trials include J2/J3/J4/J5/J6 mounts, wrist fork/dog/shoulder candidates, gripper capture, and sampled reducer motion. Full coupled motion, bearing/thrust retention, service assembly, torque, load and strength remain unqualified.
- The [three connector-keyed board candidates](electronics/CONNECTOR_KEYING_REVISION.md) independently pass native electrical and board rule, connectivity and schematic parity checks, with 851 matched electrical pin assignments. The command interface Trial06 and local angle node Trial09 are separate editable candidates. Earlier carrier Trial06, node Trial04, carrier Trial12, field Trial08 and cabinet Trial13 remain historical development references.
- The [wiring index](electronics/ACTIVE_WIRING_INDEX.md) records 60 native board-to-board conductors, 54 prospective driver/motor segments, 17 functional reservations, and 42 prospective field-switch segments (173 partial design rows). The 200-position inventory is complete for the prior header revisions, but 38 positions have only status/unknown remote endpoints; it is not a complete released harness. The keyed revision changes mating hardware and preserves net order. A separate [provisional 12-pin protected source mapping](electronics/POWER_SOURCE_CANDIDATE.md) reduces the remaining unassigned endpoint reservations to 26; it is not an installed harness. Physical installation remains unverified.
- The ESP32-S3 source is deliberately mock-only: 529 passing host checks and a cross-compiled controller object and a successful full mock-only PlatformIO ESP32-S3 build (Arduino, N8 board profile). [Build evidence](firmware/arm-s3/BUILD_EVIDENCE.md). The telemetry candidate compiled seven exact-device AVR configurations; separate simulated timing, field input and angle communication test suites are available above. There is no verified actuator HAL, hardware commissioning or safety-rated functionality. No firmware was flashed.
- The independent stop system and gravity retention, supply protection, rated motor choices, actual joint identity and physical motion/load tests are not qualified. **Do not treat a digital fit or simulation as a safe fabrication or operation release.**

Lucas created the original mechanical concept and CAD. Subsequent integrations and reviews were AI-assisted. The journal's 2-hour retrospective owner estimate is explicitly not a contemporaneous time record; no fabricated personal hours or physical results are represented.
