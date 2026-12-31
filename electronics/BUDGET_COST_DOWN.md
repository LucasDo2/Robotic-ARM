# Cost-down engineering screen — $315 project cap

31 December 2026. The full B1 arm is not priced or validated within the cap. The earlier integrated motor architecture is retained as an explicitly rejected pre-budget trial. Manufacturer/distributor listing snapshots exclude shipping, tax, duties and stock changes. No verified existing stock is credited.

| Priced subset | Cost |
|---|---:|
| Five 38 mm NEMA 17 motors + five DM320T | $88.26 |
| NEMA 23 + DM556T | $41.84 |
| **Six-axis open-loop actuation subtotal** | **$130.10** |
| 61 original named bearing occurrences (optimistic compatible-candidate mix) | $225.49 |
| **Actuators and bearings only** | **$355.59** |
| Gap before power, electronics, remaining mechanics or safety | **$40.59 above cap** |

The low-priced 38 mm NEMA17 motor was chosen for evaluation because its body is close to the original 37 mm geometry, limiting redesign. Its listed 0.42 Nm holding torque does **not** establish continuous running torque or payload. Manufacturer drawing A0491 specifies 21 N max dynamic radial load 20 mm from shaft face, 10 N axial load. For the original base pulley nominal radius 15×5/(2π) = 11.94 mm, 0.42 Nm / 0.01194 m = 35.2 N tangential belt-force difference, before pretension. This is a warning against assuming the original directly loaded shaft is suitable; determine operating torque, belt tension and shaft load or provide bearing-supported drive hardware. Body length 38 mm, 31±0.2 mm mounting-hole square, Ø5 D-shaft, 23.5±0.5 projection and Ø22 pilot. Source [manufacturer motor datasheet](https://files.omc-stepperonline.com/17HE15-1504S_Full_Datasheet.pdf).

The 2.4 Nm shoulder candidate matches the nominal 57 mm frame and 8 mm D shaft and is shorter than the integrated candidate. A $25.60 motor/DM542TE kit is cheaper but its listed 3.0 A RMS maximum is below the motor's named 4 A phase rating; do not claim full rated torque at the lower current or select merely based on price. Evaluate DM556T actual phase-current conventions and winding ratings. Open-loop drivers have no integrated encoder correction; independent joint feedback, homing and lost-position detection require redesign, not just connector substitution. Higher-speed torque curves, gravity loads, gear/shaft stress, bearing loading, duty and thermal margins must be validated before choosing either candidate.

The 61 bearing quantities are actual visible named Onshape-export occurrences, not yet confirmed physical inventory. WCP candidate 3/8 rounded hex replacement is optimistic and requires a fit check against the original true hex; using the original AndyMark hex bearing increases the amount. No team stock, owner parts, or fabrication materials are assumed available.

See [priced candidate CSV](BOM_Budget_Candidates.csv) with product URLs and gates. Cost optimization may simplify the optional passive board, use rated lower-cost interface components, shorten the harness after full joint-travel study, and reduce bearing counts only if structural and motion requirements remain satisfied. Independent stop and gravity-axis retained-load protection cannot simply be omitted. If owner-supplied bearings, original hardware, and safe fixture are available, recalculate the incremental spend; otherwise a $315 cap does not support the current complete six-axis architecture. No fabrication or purchases authorized.
