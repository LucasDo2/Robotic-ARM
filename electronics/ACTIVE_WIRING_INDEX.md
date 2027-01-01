# Current cost-down board-to-board wiring index

**AI-assisted digital design, 1 January 2027. Not a fabrication, commissioning, or powered-operation release.** This index reconciles the latest native KiCad pin maps, not the earlier integrated-motor system. The [historical 165-connection schedule](Wiring_schedule.csv) includes integrated motor P1, ALM and ENA reservations; those are **not** a verified installation schedule for the current separated DM320T/DM556T candidate drivers.

The [active board-to-board schedule](Active_Board_To_Board_Wiring.csv) contains **60 conductors across 14 proposed harness IDs**. Each board connector/pin/net on both ends was checked against the respective native project pin-map CSV, including semantically different local ground/power net names. The check covered all 120 endpoint labels; it does not establish the physical harness, board power-up behavior, pin orientation, routing, or component availability. Identical connector references on different boards are not system-wide IDs.

| Cable IDs | Candidate endpoints | Conductors | Design scope |
|---|---|---:|---|
| CMD-1…6 | Carrier J101…106 → command interface J101…106 | 24 | Six pairs of logic-level STEP/DIR with two returns each |
| ANGLE-LOCAL | Carrier J304 → cabinet diagnostic J100 | 8 | Dedicated diagnostic I²C, transmit request, receiver blank, UART TX/RX, 3.3 V and ground |
| ANGLE-1…6 | Cabinet diagnostic J1…6 → individual node J1 | 24 | Six independent protected 5 V/return/twisted A/B links |
| FIELD-LOCAL | Carrier J302 → field input J302 | 4 | Separate local 3.3 V field-feedback I²C |
| **Total** | | **60** | Not the entire machine wiring harness |

## Revision-locked source maps

- [Carrier Rev A Trial12](pcb/Arm_ESP_Carrier_RevA_Trial12/pin_map.csv), blob `4ed0d1e9bec8ad75f5dcf3365761fa35b0afb8ba`.
- [Command Rev B Trial06](pcb/Arm_Command_Interface_RevB_Trial06/pin_map.csv), blob `8d43aca7218e71102e3f4af8e6c048dab6a9c1e4`.
- [Cabinet angle link Rev A Trial13](pcb/Arm_Cabinet_Angle_Link_RevA_Trial13/pin_map.csv), blob `5cd0687be1cbb5bfd5287b766057d1d19acdef0a`.
- [Angle node Rev A Trial09](pcb/Arm_Angle_Node_RevA_Trial09/pin_map.csv), blob `e8530854c9cb5742d361c9584d6bd6cd663083b0`.
- [Field input Rev A Trial08](pcb/Arm_Field_Input_RevA_Trial08/pin_map.csv), blob `fdb00da092c9dfb253d7df837a76ed66cbc929b9`.

The current controller candidate is ESP32-S3-DevKitC-1 v1.1 N16R8, not every similarly named variant. Commands use GPIO pairs 4/5, 6/7, 8/9, 10/11, 12/13 and 14/15 per the source map. Treat these as logical command channels, not demonstrated J5/J6 output directions. The wrist differential has two independent inputs. The field I²C (GPIO16/17) and diagnostic I²C (GPIO39/41) are physically separate. On the diagnostic connector, the remaining signals are GPIO47 TX request, GPIO42 RX blank, GPIO40 UART TX and GPIO48 UART RX. The local node's UPDI connector is reserved for programming/sense, not field power.

## Outstanding connections and release gates

The following remain explicit separate design tasks rather than falsely filling in a final loom:

- **Driver-side command leads:** six J201…206 each expose 5V_OPTO, PUL sink and DIR sink; common-anode split, driver terminal polarity and timing need exact selected-driver manual and unpowered continuity validation. ENA and alarm handling are not carried by the present command board. No assumption of integrated P1 connector.
- **Motor power and phase leads:** source-specific terminals, wire ampacity, branch protection, connector retention, strain relief, thermal margin and motor shaft/drive loading must be established for each selected driver/motor. No raw motion bus on logic boards.
- **Field switches:** eighteen home/min/max positions remain conceptual and depend on actual native mounting, stops and motion ranges. Use the field board's own 24 V domain; do not connect it to 3.3 V or 5 V headers. No safety rating inferred from NC diagnostics.
- **Power and retention:** command J301 regulated 3.3 V/5 V, carrier J301 regulated 3.3 V only, cabinet J101 protected 5 V, and field J301 protected 24 V are different interfaces. Do not use USB and external 3.3 V concurrently. Independent energy isolation, stop chain, gravity-axis retained-load protection, brake proof, feedback, overcurrent, fusing, grounded enclosure and wiring remain separate engineering gates. The logic permit is not the independent stop function.
- **Cable mechanics:** all six angular feedback links are individual point-to-point A/B pairs, not one parallel multidrop bus. The current reference cable has 6.4 mm OD, 48 mm moving bend radius, 25.6 mm stationary radius (as recorded in the [node engineering note](pcb/Arm_Angle_Node_RevA_Trial09/ENGINEERING_NOTE.md)); use these as design-screen values only. Actual cable assignment, length, termination, shielding, connector pin numbering/orientation, motion clearance, abrasion, torsion, unplug access and strain relief need full integrated CAD and supplier/physical checks.
- **Misconnection controls:** board labels J101/J302/J1 etc are reused across independent boards. Use distinct harness IDs and mechanically incompatible connections wherever domain voltage or pin assignment differs; do not infer compatibility from matching connector pitch or reference. Verify keying, pin 1 at both ends and mating orientation against the delivered parts before any energization.

No hardware was built, purchased, or energized, and no physical continuity test has been performed. The 60 matched design connections are a documented partial wiring plan and complement—not replace—the native schematic sources, budget review, physical tests, and remaining engineering work.

## Additional external driver and motor candidate schedule (1 January 2027)

The [external driver and motor review](EXTERNAL_DRIVER_HARNESS_CANDIDATE.md) documents 54 additional prospective conductors in the [candidate CSV](External_Driver_Motor_Wiring_Candidate.csv), separately from the 60 native-board matches. The selected-driver revisions, actual winding/phase orientation, protection branches, ENA/ALM, cable design, independent stop and gravity load retention remain unresolved; no physical continuity or commissioning claim.

## Functional inhibit and shoulder alarm reservations (1 January 2027)

[Provisional functional inhibit/alarm CSV](Driver_Inhibit_Alarm_Reservations.csv): 14 additional functional inhibit/return conductors and 3 candidate shoulder diagnostic conductors. These are **not native-board matches**, and not a wiring release. Total design inventory: 60 native board-to-board matches + 54 prior prospective external conductors + 17 new reservations = **131 partial rows**; the local PUL/DIR/ENA split, proposed interface actuation, independent energy isolation and actual physical harness remain incomplete. See the [engineering note](DRIVER_INHIBIT_ALARM_REVIEW.md) for revision uncertainty, electrical behavior and mandatory safety separation.

## Functional field switch candidate — 1 January 2027

The [field switch mapping](Field_Switch_Wiring_Candidate.csv) contains **42 additional prospective conductor segments** (six board supply trunks, eighteen supply fanout leads, eighteen contact returns). All **24 unique native field connector endpoints** and all eighteen corresponding expander input assignments were independently matched to the actual Trial08 pin-map blob `fdb00da092c9dfb253d7df837a76ed66cbc929b9`. Each distribution point and switch contact is still prospective, with no physical terminal, cam or cable position qualified. This gives 60 matched board-to-board + 54 prospective external + 17 reserved inhibit/alarm + 42 field-switch segments = **173 partial design rows**. The count depends on the prospective fanout topology and is not a verified installation or purchased quantity. [Switch selection and limits](FIELD_SWITCH_CANDIDATE.md). The 18 contacts are for diagnostic position sensing only, not a safety-rated stop or gravity retention circuit.

### Field input host model

[Standalone functional NC field-input observer](../firmware/field-input-host/) documents the current native bit assignments and exercises explicit freshness, source separation, faults and manual recovery using synthetic observations only. [Host validation](../firmware/field-input-host/VALIDATION.md) records eight passing test groups and an independent exhaustive 262,144-vector decode check. This is not integrated with the actual ESP32-S3 hardware controller, not a powered test, and not the independent stopping circuit.


## Complete native JST position inventory (design coverage, not complete loom)

[Native connector endpoint coverage CSV](Native_Connector_Endpoint_Coverage.csv) enumerates all 52 native headers and 200 pin positions across the five active design revisions, multiplying the angle node by six distinct axis instances. Every native manifest connector net was matched to the corresponding pinned source pin map. The existing 60 board-to-board conductors give 120 matched native positions (28 headers); the candidate driver table covers 18 positions (six headers), and field switch segments cover 24 (six). Thus 40 headers/162 positions are mapped to existing design schedules, not physically installed.

The 12 remaining headers/38 positions are explicitly assigned **status, not fictitious remote endpoints**: carrier J301 (3), command J301 (5), cabinet J101 (2) and field J301 (2) are unassigned regulated/protected supply positions; carrier J303 (6) is reserved conditioned diagnostics; command J302 (2) is a provisional functional permit interface, not independent stopping; six angle-node J2 UPDI (18) are reserved service positions, potentially one removable tool harness rather than six installed cables. No unknown signals are bridged or invented. Remaining power terminal selection/protection, actual permit/mating circuit, programming tool, diagnosis, cable gauge/route/length and physical verification remain open. Existing 173 partial design-row total is unchanged. All 200 positions are accounted for in the design inventory; this does not prove installation or safety.


**Connector-keying development checkpoint (January 1):** [Editable candidate archive and pin audit](CONNECTOR_KEYING_REVISION.md) corrects the mating-family design in three separate checked boards. The 200-position inventory above describes the prior native revisions and their 173 partial design rows; it is not the final mated harness. The new five affected header occurrences preserve net order: carrier J301 Micro-Fit 3; carrier/field J302 ZH-4; field J301 GH-2; cabinet J101 Mini-Fit Jr 2. Reconcile new actual housings, crimp contacts, conductor endpoints and length after cabinet fitting. No external harness has been commissioned.


**Trial59/60 provisional sleeve update:** the changed I²C route between carrier and field ZH4 candidates screens at 202.785 mm with 10 mm bend radius, and the GH field-pair path to the earlier *unassigned terminal breakout reserve* screens at 474.255 mm, also R10. OD4.5 mm geometry is only a sleeve reserve, not a wire length or connector/termination qualification. [Source and mating ledger](CONNECTOR_KEYING_REVISION.md); select B4B-ZR-3.4 variant on 1.51 mm substrate. Installed axis identity and actual endpoint verification remain required; continuity of an uninstalled loom does not prove correct joint identity.


**Installed joint identity must be verified independently.** [Proposed six-axis acceptance matrix](../firmware/axis-identity-host/matrix.csv) and [host-only negative-swap checks](../firmware/axis-identity-host/VALIDATION.md) preserve design channel, driver/motor candidate, switch roles and angle-node IDs, but require independently observed physical sites before acceptance. A detached continuity check or correct node ID alone cannot detect coordinated joint interchange. Physical verification remains zero of six.


**Protected source concept — January 1:** [12 provisional low-voltage source endpoint assignments](Power_Source_Candidate.csv) and [current/rail rationale](POWER_SOURCE_CANDIDATE.md) use the existing cabinet's HDR field and logic envelopes plus a candidate 5-to-3.3 V converter. Remaining 26 permit/diagnostic/service reservations retain explicit unassigned status; all supply protection, exact remote terminals, physical wiring and commissioning are still unqualified. No claim of complete harness or released power circuit.
