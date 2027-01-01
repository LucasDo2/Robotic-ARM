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

## Additional owner stock and replacement prices (15:59 CT)

Owner confirmed that belts, gears and pulleys are also already held. The primary gross BOM continues to include replacement-cost benchmarks for all these components. Do not deduct them from gross accounting; deduct only in the separate new-spend column if the actual owner parts match the original geometry, material and service condition. The four belts have 50/55/75/75 distinct teeth in the source STEP; verified lower-cost 250/275/375 mm candidate total $13.88 (previous $32.41). WCP direct pulley/gear candidates plus those four belts total $85.81; custom 22T/62T/46T pulleys, 56T bearing-seat gears, and 92T bevel solids still require exact replacement quotes. Standard 56T hex-bore gear is not a direct replacement for the original stepped bearing seat.

The revised partial priced basket is **$1012.67 gross**, provisional owner-stock replacement-cost credit **$395.42**, and known/allowance new purchases **$617.25**. These are partial benchmarks including explicitly labeled safety evaluation parts and optional allowances, not an approved or complete final BOM; all unknown fabricated gear prices and safety design, missing requirements, shipping/tax remain open. No full freely moving arm is qualified under the $315 cash target.

See [alternative electronics comparison](COST_DOWN_ALTERNATIVES.csv). The compact controller ($6.99), integrated PWM N20 ($4.90), cheaper logic converter ($8.50), and TMC2209 driver-carrier alternative ($39.45 for five) may lower actual spend, but are mutually exclusive substitutions and not included again in the primary BOM. The 1.5 A RMS/module thermal rating, supply transient limit, 24 GPIO pin audit, gripper fit/jam current, actual isolation and independent stop/retention must be verified. The direct-driver electronics benchmark $221.62 is before independent protective circuits, PCB carrier, remaining hardware and fabrication; TMC alternative $194.52 is provisional if proven. Preserve the original pre-budget and cost-down CAD trials. A mechanically restrained low-voltage logic/fit demonstrator may be a credible staged alternative, not a claim of freely moving arm performance. No purchase or physical operation.


## Latest active command and cost-down screen (17:14 CT)

The new lower-cost candidate architecture includes five 17HE15-1504S motors ($21.71 set), five DM320T drivers ($66.55), one 23HS32-4004S ($18.92), one DM556T ($22.92), S-350-24 supply ($25.72), Dold LG5925-48-61-24 two-channel stop relay ($143), and IDEM ES-P-230001 2NC/1NO enclosed emergency-stop actuator ($43). Separate price snapshot: **$341.82** for these seven groups alone, $26.82 over the $315 cap before brakes, controller, remaining independent stop components, cabinet, PCB, harness, feedback, hardware, fabrication, shipping or tax. These candidates are not purchase-ready; exact driver revisions, input ratings, relay feedback/contactor architecture, load retention, and physical performance remain to be qualified. A less expensive single-channel relay was not accepted as an equivalent safety architecture. [IDEM distributor datasheet](https://cdn.automationdirect.com/static/specs/idemestops.pdf). Owner-held bearings, shafts, belts, gears and pulleys remain listed at gross replacement value; separately credit matching stock against incremental purchases. The earlier priced basket remains historical and is not added to this new core screen.

Editable [Rev B command interface](pcb/Arm_Command_Interface_RevB_Trial06/) has passed native digital layout and pin-mapping checks, but does not implement safety-rated interruption, gravity retention, field-feedback reception or complete hardware integration. No purchase or physical test is implied.

## 1 January 2027 — independent cost recheck

The [LE-400-24](https://www.omc-stepperonline.com/400w-24v-16-6a-115-230v-switching-power-supply-stepper-motor-cnc-router-kits-le-400-24) is listed at $19.86 for a 400 W, 24 V/16.6 A nominal supply, 215 × 115 × 30 mm, saving $5.86 versus the provisional S-350-24. It is **only an alternate screening part**, not an automatic replacement: exact inrush, protective-earth and input isolation, output transient/regenerative behavior, restart behavior, enclosure mounting and fault protection need verification. The supplier's product page and linked data sheet must be reconciled before selection.

| Partial essential groups | Lower-cost price screen |
|---|---:|
| Five NEMA17 motors, five DM320T drives, one NEMA23 motor and one DM556T | $130.10 |
| LE-400-24 alternative | $19.86 |
| Dold LG5925-48-61-24 | $143.00 |
| IDEM ES-P-230001 | $43.00 |
| **Partial new cash subtotal** | **$335.96** |
| Historical owner-stock replacement-cost benchmark | $395.42 |
| **Partial gross benchmark** | **$731.38** |

Vendor-listed pre-tax prices use the lowest warehouse tier (five-drive quantity price for DM320T); US local-stock surcharges and shipping are not included. [DM320T](https://www.omc-stepperonline.com/digital-stepper-driver-0-3-2-2a-10-30vdc-for-nema-8-11-14-16-17-stepper-motor-dm320t), [DM556T](https://www.omc-stepperonline.com/digital-stepper-driver-1-8-5-6a-20-50vdc-for-nema-23-24-34-stepper-motor-dm556t), [Dold price and model](https://www.automationdirect.com/adc/shopping/catalog/safety/safety_relay_modules/2-channel_e-stop_-z-_safety_gate_relays/lg5925-48-61-24), [IDEM model](https://www.automationdirect.com/adc/shopping/catalog/pushbuttons_-z-_switches_-z-_indicators/emergency_stop_control_stations/es-p-230001). The owner-stock replacement benchmark is historical and incomplete, not a new quotation. The gross scenario exceeds $315 by $416.38 before controller, contactors, brakes, feedback, wiring, PCB, fabrication, and other unpriced items; even without owner stock the partial cash subtotal exceeds $315 by $20.96. No verified equivalent cheaper independent stop/gravity-retention architecture has been established. Leave full moving-arm budget and safety qualification open; do not downgrade independent protection to fit the cap. This is an alternative quote screen, not a new completed BOM or order.

### Integrated versus external-driver architecture comparison (2027-01-01, AI-assisted review)

Compared manufacturer price tiers on 1 January, before local-stock charges, shipping, taxes, power, brakes and protection. This is an architecture reference, not a substitution into the $335.96 partial cash scenario above.

| Six-axis reference | Motor/drive only | Stock + motor/drive reference |
|---|---:|---:|
| Two three-packs of 23HE22-2804S, six DM542T V4.0 | 2 × $30.95 + 6 × $19.02 = $176.02 | $571.44 |
| Six iSV57T-130S integrated servos | 6 × $79.02 = $474.12 | $869.54 |

[Three-motor pack](https://www.omc-stepperonline.com/3pcs-e-series-nema-23-stepper-motor-bipolar-1-8deg-1-26-nm-178-04oz-in-2-8a-57x57x56mm-4-wires-3-23he22-2804s) lists 1.24 Nm holding torque and 2.8 A; this holding number is not continuous dynamic torque. [DM542T](https://www.omc-stepperonline.com/digital-stepper-driver-1-0-4-2a-20-50vdc-for-nema-17-23-24-stepper-motor-dm542t) is currently V4.0, 18–50 VDC and 1–4.5 A stated range, so validate current conventions and exact version. [Integrated servo](https://www.omc-stepperonline.com/nema-23-integrated-easy-servo-motor-130w-3000rpm-0-45nm-63-73oz-in-20-50vdc-servo-motor-short-shaft-isv57t-130s) lists 0.45 Nm rated and 130 W at 3000 rpm; page shows China backorder and US stock with local surcharge, so tier cost is illustrative, not a delivered quote. Neither six-identical-motor option has been validated for the original joint geometry or loads. The existing mixed NEMA17/23 motor-and-driver price reference ($130.10) is actually lower than the all-NEMA23 architecture illustration. Preserve that as a candidate until axis-specific torque curves, reductions, actual moving mass, thermal and shaft/mount geometry requirements are evaluated.

Common pulse/direction wiring is a possible modular architecture, but an independent motor encoder does not certify downstream belt/gearing position. Integrated electronics are attractive for simpler wiring, yet not a budget solution. The owner-requested gross cap remains $315 including already-owned parts; the historic replacement benchmark alone exceeds it by $80.42. An incremental cash-only cap or staged non-gravity-axis bench project would be a different scope and is not adopted without the owner's decision. Safety hardware cannot be removed to meet the cap. No selection, order or physical test.

## 1 January 2027 — functional position-switch procurement extension

A named gold-contact microload lever candidate replaces the earlier unpriced D2F family placeholder for the eighteen separate diagnostic home/min/max inputs. The [SS-01GLP supplier page](https://www.mouser.com/en/ProductDetail/Aratas/SS-01GLP?qs=Rh%252BaoYk36r7h7%252B7DeX3JTQ%3D%3D) lists $1.26 each at the ten-piece price break, so 18 × $1.26 = **$22.68** before possible import tariff, tax or shipping. This does not include mounting, cams, cable, connector mating hardware or protection; alternative compact switches may change the total. See [field contact review](FIELD_SWITCH_CANDIDATE.md) for the limits. The previous $335.96 partial cash and $731.38 partial gross scenario, if extended with this additional unpriced-until-now switch group alone, becomes **$358.64 partial cash and $754.06 partial gross**. These are incomplete comparison subtotals, not the complete budget, and the $315 gross cap remains infeasible. No new purchase authorization or final SKU selection.

## 1 January 2027 — native mating connector benchmark

The [JST candidate audit](JST_MATING_CONNECTOR_REVIEW.md) and [SKU-level procurement count](JST_Mating_Connector_Candidates.csv) identify 40 housings and 162 contact positions for the 173 partial wiring rows. US distributor price tiers give **$10.43** for this incomplete set, before wire, tools, other connectors, full native extras, freight, taxes and tariff. The previous $358.64 new cash and $754.06 gross scenario, extended by this additional mating kit alone, becomes **$369.07 partial cash; $764.49 partial gross**. These remain comparison subtotals, not the completed arm cost, and no purchases are approved.
