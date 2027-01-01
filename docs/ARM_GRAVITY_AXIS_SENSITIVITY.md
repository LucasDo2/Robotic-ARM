# Gravity-axis drive planning sensitivity

**AI-assisted digital engineering study — 1 January 2027. Not a payload rating, motor selection, brake capacity, or physical/operational release.** This uses a historical Trial26 native solid inventory, not the final updated Onshape export. Rigid-body assignments, physical densities, repaired wrist masses and actual limits remain unknown.

The measured candidate shoulder (X=0, Z=114.300 mm) and elbow (X=94.501636, Z=294.187967 mm) axes are parallel to world Y; center separation is 203.2 mm. The original folded pose cancels part of the shoulder gravity moment and is not a conservative extended-load case. For a preliminary two-link sensitivity calculation, let S and E be their XZ positions and p_i a leaf's centroid. Define two mass-moment vectors (kg·mm):
- A = sum of proximal m_i(p_i−S) plus distal sum m_i(E−S).
- B = distal sum m_i(p_i−E).
- Independently aligning these vectors horizontally gives an illustrative maximum shoulder torque g(|A|+|B|)/1000 and elbow torque g|B|/1000. Actual physical travel, gearing and constraints may not admit these orientations.

A read-only independent calculation on Trial26 was reproduced using the same explicit provisional membership: root leaves 0–194 with centroid Z>150 mm, treating leaves at radial distance >45 mm from E as distal except structural upper-arm leaf 165; distal leaves 364–388, 494–498 and 504–516; proximal elbow-stage leaves 389–490 and 499–503. Counts 274 provisional moving leaves, 152 distal. Two surface-only old bevel occurrences 66/87 lack valid solid centroids and are omitted. This is a coarse geometric grouping, not a mate-derived rigid assignment.

Densities in g/cm³: structural bodies at source 127/134/165/172, light/heavy 1.1/2.7; compliant wheels 1.0/1.3; mixed tooling compound 388 1.1/7.85; other modeled hardware 2.7/7.85. Four candidate moving NEMA17 motor body occurrences use supplier-listed 0.280 kg instead of solid-envelope density. Each volume is converted from mm³ to cm³ then grams to kg; g=9.80665 m/s². These choices are sensitivity assumptions, not material specifications.

| Quantity | Light | Heavy |
|---|---:|---:|
| Shoulder moving mass (kg) | 5.476 | 13.711 |
| Elbow distal mass (kg) | 3.868 | 9.793 |
| Distal COM radius about elbow (mm) | 203.149 | 220.727 |
| Shoulder proximal/transport moment contribution (N·m) | 10.442 | 26.171 |
| Elbow distal gravity torque in illustrative horizontal alignment (N·m) | 7.705 | 21.198 |
| Shoulder illustrative combined extended gravity torque (N·m) | 18.147 | 47.370 |

Independent reproduction confirmed these results. No payload is included. An additional 1 kg at a 0.5 m horizontal lever arm would add 4.903 N·m. The final integrated mass and COM must be recalculated once the moving-member assignments, actual materials and updated wrist/encoder mounts are established.

## Ratio and motor screening

The historical inventory labels the shoulder subassembly “NEMA 24 V2 10:1 Assembly” and the elbow “NEMA 17 100:1”; the owner’s original description gives approximately 100:1 shoulder and 80:1 elbow. Names and intended design are not measurements of complete output ratios. Verify actual cascaded stages, input/output rotation, backdrive and output load ratings.

Using illustrative total efficiency η=0.70, loaded-axis motor torque requirement for gravity alone is T_motor=T_joint/(ratio×η). The high scenario gives:

| Axis/assumed ratio | Motor torque for gravity only | Illustrative 2× gravity margin |
|---|---:|---:|
| Shoulder 10:1 | 6.767 N·m | 13.534 N·m |
| Shoulder 100:1 | 0.677 N·m | 1.353 N·m |
| Elbow 80:1 | 0.379 N·m | 0.757 N·m |
| Elbow 100:1 | 0.303 N·m | 0.606 N·m |

The [23HS32-4004S manufacturer pull-out curve](https://www.omc-stepperonline.com/download/23HS32-4004S_Torque_Curve.pdf) gives roughly 1.64 N·m at 300 rpm for a 36 V, DM542T, 4.2 A peak test. This is a different voltage/driver from the current 24 V DM556T candidate, and a pull-out boundary is not continuous available torque or an accepted design margin. The [17HE15-1504S manufacturer specification](https://www.omc-stepperonline.com/e-series-nema-17-bipolar-42ncm-59-49oz-in-1-5a-42x42x38mm-4-wires-w-1m-cable-connector-17he15-1504s) lists 0.42 N·m nominal holding torque and 280 g mass. Even that static holding value is below the illustrative 2× heavy-scenario requirement at either elbow ratio; actual moving torque is lower and requires verified driver/voltage/current/running curve. Slower operation, lighter distal components, counterbalance, a correctly qualified reduction or larger appropriately rated drive may be considered; no candidate is certified to carry a load. Acceleration, friction, backlash, shock, thermal duty, bearing and reduction ratings, and wire/drive protection remain open.

Gravity-driven motion requires independently verified load retention under loss of power, drive fault and stop. Do not credit energized holding torque or unverified reducer friction as retention. A normal holding brake is not assumed to be a safety-rated dynamic stop. The budget remains the owner's requested $315 gross including the replacement cost of already-owned bearings, shafts, gears, belts and pulleys; the historical owned-stock benchmark $395.42 exceeds that before any new drive expense. Keep the mixed $130.10 motor/drive reference provisional, do not remove protective functions or silently change the budget definition. No purchases or hardware testing.
