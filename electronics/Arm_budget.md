# Six-axis arm purchasing review • 1 January 2027

**$315 gross is impractical for this design.** Priced owner stock alone exceeds it by $80.42. The proposed partial basket is $850.92 gross, $535.92 above budget. Even with matching stock, the estimated new spend exceeds $315 by $140.50. No complete build price or purchase release is available.

[Public snapshot 5c43833983](https://github.com/LucasDo2/Robotic-ARM/commit/5c4383398300ba0d41c120d886e1b8521993764a) · [Line-item ledger](Arm_reconciliation.csv) · USD from repository price snapshots. Supplier links are provided for rechecking. Live prices, stock, warehouse premiums, freight, tariffs and tax are unverified.

## Reconciliation

| Scope | Cash if stock matches | Gross replacement |
|---|---:|---:|
| Five NEMA17s, shoulder NEMA23 and six separate drives | $130.10 | $130.10 |
| S-350-24 supply | $25.72 | $25.72 |
| Dold relay and IDEM stop station | $186.00 | $186.00 |
| Priced owner stock | $0.00 | $395.42 |
| 18 SS-01GLP functional switches | $22.68 | $22.68 |
| Mapped JST mating kit | $10.43 | $10.43 |
| **Main candidate before diagnostic components** | **$374.93** | **$770.35** |
| Diagnostic components and magnets, mating items removed | $80.57 | $80.57 |
| **Proposed partial basket** | **$455.50** | **$850.92** |

The [earlier screen](https://github.com/LucasDo2/Robotic-ARM/blob/5c4383398300ba0d41c120d886e1b8521993764a/electronics/BUDGET_COST_DOWN.md) checks out. Substituting the $19.86 LE-400-24 gives $335.96 cash before switches and JST, then $369.07 cash and $764.49 gross. The $5.86 difference restores the documented S-350-24 candidate. Neither supply has passed system qualification.

The [diagnostic BOM](https://github.com/LucasDo2/Robotic-ARM/blob/5c4383398300ba0d41c120d886e1b8521993764a/electronics/pcb/Arm_Cabinet_Angle_Link_RevA_Trial13/Combined_Trial13_Trial09_Carrier_Additions_BOM.csv) covers six Trial09 nodes, Trial13 cabinet and the Trial12 carrier connector addition. From $87.55 remove $6.98 in PHR-4, PHR-3, XHP-8, VHR-2N and SPH/BXH/BVH contacts. This deliberately excludes extra programming and power mates and spares along with overlaps. Use the [mapped kit](https://github.com/LucasDo2/Robotic-ARM/blob/5c4383398300ba0d41c120d886e1b8521993764a/electronics/JST_MATING_CONNECTOR_REVIEW.md) once. BXH and SXH are different purchasing references for overlapping positions. Verify exact terminations. Keep PCB headers. Omit Trial04, separate AS5600/magnet estimates and the old I²C mux.

## Inventory and double counting

- [Inventory](https://github.com/LucasDo2/Robotic-ARM/blob/5c4383398300ba0d41c120d886e1b8521993764a/hardware/BOM_original_inventory.csv) shows 10 + 9 + 13 + 18 + 11 = 61 bearing occurrences. Six two-packs cover the last eleven with one spare. [Procurement](https://github.com/LucasDo2/Robotic-ARM/blob/5c4383398300ba0d41c120d886e1b8521993764a/hardware/BOM_Procurement_Candidates.csv) and [budget rows](https://github.com/LucasDo2/Robotic-ARM/blob/5c4383398300ba0d41c120d886e1b8521993764a/electronics/BOM_Budget_Candidates.csv) describe overlapping hardware. Count bearings $256.62, shafts $52.99, belts $13.88, pulleys $49.95 and gears $21.98 once. Check physical counts, profiles, cut allowance, material and condition. Missing stock increases cash. Custom 22/62/46T pulleys, 56T gears and two 92T bevel labels without solids lack replacement quotes.
- The ACCOUNTING row reproduces 37 older lines at $1,012.67 gross and $617.25 cash. Including switches and JST gives 39 priced lines at $1,045.78 gross and $650.36 cash. This mixed historical basket includes N8 and Fuji ($75 together) and $243.43 in reference lines including cable, brake trials, fasteners, gripper, inserts, collars and pins. Cross-check gross by subtracting $75 and $243.43, adding IDEM $43 and diagnostics $80.57. Revalidate reference quantities before including them. The CSV sums only the two included columns. Blank amounts remain outside the calculation.
- [Older alternatives](https://github.com/LucasDo2/Robotic-ARM/blob/5c4383398300ba0d41c120d886e1b8521993764a/electronics/COST_DOWN_ALTERNATIVES.csv) include Zero, TMC2209, buck, PWM gripper, D2F and generic interface ICs. Do not stack them with the active boards, DFR1278 path or [SS-01GLP](https://github.com/LucasDo2/Robotic-ARM/blob/5c4383398300ba0d41c120d886e1b8521993764a/electronics/FIELD_SWITCH_CANDIDATE.md). D2HW, integrated drives, old patch board, Pilz and other stop station options also stay separate.

## What still needs pricing and proof

1. [Active wiring](https://github.com/LucasDo2/Robotic-ARM/blob/5c4383398300ba0d41c120d886e1b8521993764a/electronics/ACTIVE_WIRING_INDEX.md) has 60 board matches + 54 prospective driver/motor + 17 inhibit/alarm reservations + 42 field segments = 173 partial rows. Only 40 housings and 162 contacts are mapped (163 contacts priced), versus 52/200 if all mated. Quote cable lengths, flex routing, splices, strain relief, tooling, terminals, field cams and mounts.
2. Price the exact v1.1 N16R8 controller, remaining carrier, command Trial06 and field Trial08 components, regulated rails, ten bare boards and assembly, gripper drive, enclosure and structural fabrication. Check six revised cycloidal discs and up to six additional relief revisions separately from owned gears.
3. The relay and station cover only part of the independent stop system. Resolve rated isolation, contactors and monitoring, branch protection, regeneration, grounding, gravity retention, brake sizing, mounting and proof under load. SWB samples lack demonstrated suitability on the single-shaft motors. NC switches, logic inhibit and angle feedback provide no independent safety credit. Preserve these requirements when comparing costs.


## Follow-up: connector keying candidate revision

[Keyed connector mating ledger](KEYED_CONNECTOR_MATING_LEDGER.csv) quotes the candidate five headers, five housings and 17 loose contacts (two ZH spares), conditional indexed reference $4.87. The historical basket above included two old XHP-4 housings ($0.13 at prior quantity rate), eight old SXH contacts ($0.328 at prior rate), and a diagnostic B2P-VH header ($0.16). Conditionally replacing those lines removes $0.62 rounded and adds $4.87: **$459.75 partial new cash / $855.17 partial gross** with the same $395.42 owner-stock replacement benchmark. The source ledger remains the prior historical reconciled baseline, not silently rewritten; re-quote quantity breaks and GH backordered stock, and add actual wire, tooling, shipping, missing protective parts and fabrication. These are incomplete estimates, not purchase authorization. The $315 requested gross cap is still infeasible.
