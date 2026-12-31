# Cost-down engineering screen — $315 project cap

31 December 2026. The full B1 arm is not priced or validated within the cap. The earlier integrated motor architecture is retained as an explicitly rejected pre-budget trial. Manufacturer/distributor listing snapshots exclude shipping, tax, duties and stock changes. No verified existing stock is credited.

| Priced subset | Cost |
|---|---:|
| Five 38 mm NEMA 17 motors + five DM320T | $88.26 |
| NEMA 23 + DM556T | $41.84 |
| **Six-axis open-loop actuation subtotal** | **$130.10** |
| 61 original named bearing occurrences (direct-fit candidate mix; 1 spare) | $256.62 |
| **Actuators and bearings only** | **$386.72** |
| Gap before power, electronics, remaining mechanics or safety | **$71.72 above cap** |

The low-priced 38 mm NEMA17 motor was chosen for evaluation because its body is close to the original 37 mm geometry, limiting redesign. Its listed 0.42 Nm holding torque does **not** establish continuous running torque or payload. Manufacturer drawing A0491 specifies 21 N max dynamic radial load 20 mm from shaft face, 10 N axial load. For the original base pulley nominal radius 15×5/(2π) = 11.94 mm, 0.42 Nm / 0.01194 m = 35.2 N tangential belt-force difference, before pretension. This is a warning against assuming the original directly loaded shaft is suitable; determine operating torque, belt tension and shaft load or provide bearing-supported drive hardware. Body length 38 mm, 31±0.2 mm mounting-hole square, Ø5 D-shaft, 23.5±0.5 projection and Ø22 pilot. Source [manufacturer motor datasheet](https://files.omc-stepperonline.com/17HE15-1504S_Full_Datasheet.pdf).

The 2.4 Nm shoulder candidate matches the nominal 57 mm frame and 8 mm D shaft and is shorter than the integrated candidate. A $25.60 motor/DM542TE kit is cheaper but its listed 3.0 A RMS maximum is below the motor's named 4 A phase rating; do not claim full rated torque at the lower current or select merely based on price. Evaluate DM556T actual phase-current conventions and winding ratings. Open-loop drivers have no integrated encoder correction; independent joint feedback, homing and lost-position detection require redesign, not just connector substitution. Higher-speed torque curves, gravity loads, gear/shaft stress, bearing loading, duty and thermal margins must be validated before choosing either candidate.

The 61 bearing quantities are actual visible named Onshape-export occurrences, not yet confirmed physical inventory. The earlier $225.49 optimistic bearing subtotal is superseded: WCP-0784 rounded 10.25 mm circular bore will not clear standard 3/8-inch hex sharp corners (across corners 10.999 mm), so it is rejected as a direct replacement. The independent sourcing basket uses genuine AndyMark true hex bearings, WCP alternatives, and six Thrifty Bot 35×47 two-packs ($256.62). Nonflanged commodity 6807 and FR6 alternatives reduce the candidate basket to $207.78 only if retention, fit and load ratings are verified; that scenario still produces $337.88 for motors/bearings alone. No quantity removed based on unresolved overlapping bearings. No team stock, owner parts, or fabrication materials are assumed available.

See [priced candidate CSV](BOM_Budget_Candidates.csv) with product URLs and gates. Cost optimization may simplify the optional passive board, use rated lower-cost interface components, shorten the harness after full joint-travel study, and reduce bearing counts only if structural and motion requirements remain satisfied. Independent stop and gravity-axis retained-load protection cannot simply be omitted. If owner-supplied bearings, original hardware, and safe fixture are available, recalculate the incremental spend; otherwise a $315 cap does not support the current complete six-axis architecture. No fabrication or purchases authorized.

## Explicit procurement entries and new CAD screening

The [candidate BOM](BOM_candidates.csv) and [cost-down purchasing matrix](BOM_Budget_Candidates.csv) now list concrete manufacturer candidates or dimensioned fabrication entries and quantified planning positions. Where a quote or physical sizing decision is still necessary, the price column explicitly says so; unquoted items are not included in a misleading total. Do not combine historical actuator alternatives with the current cost-down architecture.

Trial16 preserves original mounting planes and base center. Exact base motor body, pilot, shaft, connector and unplug reserve clear in neutral. The other four motors only intersect the same source part pairs which already had native overlaps; magnitudes differ, so these need correction, not waiver. Trial17 is the actual 82 mm shoulder alternative with vendor A1214 21±1 mm D shaft, registered 3.2 mm spacer and round entry/D-cut relief; all sixteen shaft tolerance corner BREP tests zero overlap and the minimum nominal end clearance is 0.6 mm. No running torque, mounting strength or physical qualification inferred. See [CAD Trial16/17 files](../CAD/integration/).

## Owner-stock accounting (updated 31 December 2026)

The owner confirms the bearings and shafts are already in hand and explicitly asks that their replacement cost remain in the gross BOM. They remain included in all replacement-value totals. The budget CSV separately shows estimated new cash spend and provisional owner-stock credits, subject to matching exact sizes, quantity and condition. No other stock or donation is assumed.

The expanded priced basket totals **$999.60 gross replacement value**, including **$309.61** of owner-reported bearing and shaft replacement value, for **$689.99** incremental priced purchases. These are incomplete planning subtotals including listed prices, labeled minima and provisional allowances/optional items; they exclude unquoted gear variants, fabrication, protection and other release needs, freight and tax. Neither a gross budget nor a final out-of-pocket complete build has been demonstrated within $315. The primary BOM total always includes the owned parts, as requested.

The newly reconciled four belt-like bodies give candidate pitch lengths 250, 275, and two 375 mm. [Mechanical procurement and cut list](../hardware/BOM_Procurement_Candidates.csv) distinguishes counted, inferred and held items. DFRobot DFR1278 is the $3.40 gripper motor candidate, with actual jam current and grip/shaft geometry to verify; brake reference prices SWB-03 $32.67 (2 Nm) and SWB-01 $31.53 (0.25 Nm), both 24 V. Neither brake is rated for the current full mechanism without load analysis and mechanically supported mounting; existing selected candidate steppers are single-shaft. Keep all required hardware protections.
