# Engineering journal

## Time accounting

- **2026-09-07 — original development record:** 2 hours (project-owner retrospective estimate requested on 31 December 2026; not a contemporaneous time record).
- **2026-12-31 — B1 inspection and AI-assisted integration:** not counted as Lucas's personal hours. This entry documents actual engineering activity; personal session duration was not independently recorded.
- **2027-01-01 — AI-assisted CAD, PCB, firmware, analysis and documentation:** personal session duration was not independently recorded and no owner hours are added.
- **Retrospective personal subtotal in this GitHub journal:** 2 hours. This does not replace or total the separate existing Forge journal.

## 2026-09-07 · Public design record

The [commit trail](CREDITS.md) records the README and CAD links. Lucas described a stackable cycloidal stage, independent wrist transmissions and a spring-loaded roller gripper. See the [owner’s journal](https://forge.hackclub.com/projects/1393) for the original narrative. These dates describe repository activity, not fabrication dates.

## 2026-12-31 · B1 inspection and integration review

Times are Central time from the local engineering records. This entry summarizes prior work and a documentation cross-check. No hours or physical results are inferred.

| Time | Recorded evidence | Decision |
|---|---|---|
| 14:20 | STATUS.md identifies 39 top-level instances in the [original B1 workspace](https://cad.onshape.com/documents/60e6859718664aa3485f638b/w/4dbe956d3237baf7438a4cc8/e/01f9e1ce06f69b4adf0fb255) | Preserve the original and review the visible export separately |
| 14:26 | ELECTRONICS_ENGINEERING_LOG.md compares integrated STEP/DIR and CANopen drives | Defer selection pending mount, mass, continuous torque and power-off retention checks |
| 14:30 | Visible AP214 STEP exported in mm, Z up. First importer rejected a conical surface angle | Retain the source file and try an independent reader |
| 14:37 | OCP STEPCAFControl_Reader imported one root, four assembly occurrences including the root, 394 leaf occurrences and 541 solids | Investigate seven invalid imported leaves before relying on their geometry |

### What the import flagged

![Y–Z projection of 392 leaf centroids with seven flagged inventory indices](b1.svg)

Each point represents one reported geometric centroid in the exported pose. Two records lack centroids. The view drops X, so points can coincide. Labels are one-based positions in the full inventory’s leaves array. The plot locates records for inspection and cannot establish contact or clearance.

| Leaf | Parent under Robotic ARM | Imported name | Solids in leaf |
|---:|---|---|---:|
| 16 | Root | Part 5 | 1 |
| 207 | NEMA 24 V2 10:1 Assembly &lt;1&gt; | Part 5 | 1 |
| 261 | NEMA 24 V2 10:1 Assembly &lt;1&gt; | 0:1:1:87 | 25 |
| 287 | Assembly 1 &lt;1&gt; | 0:1:1:92 | 39 |
| 372 | NEMA 17 100:1 &lt;1&gt; | Part 5 | 1 |
| 380 | NEMA 17 100:1 &lt;1&gt; | Part 5 | 1 |
| 394 | Root | 0:1:1:94 | 88 |

BRepCheck_Analyzer returned false at the leaf level. A compound failure does not identify which constituent solids failed. Compare each occurrence with its native source and a fresh export. Isolate failing subshapes, correct the transfer or geometry in a separate revision as warranted, then repeat the checks. All seven remain open.

### Reproducing the baseline

The following identifiers describe the original input. The neutral STEP archive is now available in [CAD/baseline](../CAD/baseline/README.md); internal notes remain private.

- **Robotic_ARM_B1_Original_Visible.step** · 29,068,815 bytes · SHA-256 `2533992E33A88A879A154FC3070895D093C2B871364F7CD6668130B5438B5036`
- **Robotic_ARM_B1_Original_Visible.xde_inventory.json** · SHA-256 `30C6342442FCA2A9B712511E119A24A87811BEAEB445BD7FB4159E7615EA5639`

The documentation review rechecked the hashes, counted **91 PRODUCT records** and **394 NEXT_ASSEMBLY_USAGE_OCCURRENCE relationships** in STEP, summed the leaf solid counts and filtered for false validity flags in the stored full XDE inventory. It did not rerun the geometry kernel. STEP relationships and XDE leaf occurrences are separate counts even though both equal 394. Neither counts purchasable items.

Five occurrences named Nema 17 (37) have a local Y span of 60 mm. An integrated drive needs a separate mounting and cable-space check. The original shoulder description and the NEMA 24 and NEMA 17 assembly names also require reconciliation before motor selection.

---

## Entry template · YYYY-MM-DD · subsystem

- **Contributor and assistance** — name, role, AI involvement and reviewer.
- **Question** — what changed, why and which validation row applies?
- **Source** — fixed revision, configuration, tool version, units and input hash.
- **Illustration** — insert an approved relative image with alt text, scale, orientation and credit. Explain what it shows.
- **Method** — identify digital analysis or physical test, setup, acceptance threshold and assumptions.
- **Observation** — measured value with units, uncertainty, evidence link and pass, fail or unresolved outcome.
- **Decision** — alternatives considered, remaining risk, next owner and retest date. Record only actual time spent.

## 31 December 2026 — AI-assisted integrated assembly review

![Trial15 actual digital assembly, tentative wiring and translucent pedestal](images/Integrated_Trial15_cover.png)

Created a full neutral arm assembly and candidate routed harness, tested geometry reimport and exact static cable intersections, and recorded why the existing integrated-drive design must change under the new project budget. See [engineering log section 8](ENGINEERING_LOG.md#8-complete-neutral-assembly-cable-checks-and-revised-cost-gate-ai-assisted-31-december-2026) and the native verification data. Trial15 is a historical pre-budget prototype, not completed physical hardware. Owner time: not added (AI-assisted entry).

## 31 December 2026 — AI-assisted coupling fit improvement

Redesigned the low-cost motor placement spacers and mating D-shaft/rounded-hex coupling interfaces while preserving the original arm and re-clocking three existing spacer parts. The final wrist candidate reimported 13/13 valid solids and had zero exact static retained-source and candidate overlaps. [Editable evidence and method](../CAD/integration/6DOF_CostDown_Couplings_Trials19_20_21.zip). This is not full-motion or physical testing. Owner time: not added (AI-assisted).


## 1 January 2027 — AI-assisted wrist transfer recovery and fit investigation

![Measured source bearing stack and proposed nominal axial correction, digital schematic](images/Wrist_Bearing_Stack_Diagnostic.svg)

The two wrist gears originally appeared as open shells after translation. Inspection identified 80 source offset surfaces omitted by the local importer, and a source-derived compatible spline conversion recovered the 865-face closed solid. Independent geometry comparison preserved all 785 previously imported faces and all source edge and vertex geometry; individual trim tolerances did change and are documented. The newly recovered gear now permits actual solid-vs-solid bearing interference checks. The figure is an axial schematic of measured bearing intervals and a proposed correction, not a manufactured assembly. J2–J4 cap sensor mount and J3 stationary collar candidates also passed static digital fit screens. See [engineering log section 18](ENGINEERING_LOG.md#18-source-wrist-gear-transfer-diagnosis-and-stationary-angle-sensor-development-2027-01-01-ai-assisted-digital-development) for formulas, values, limits and next steps. Owner time: not added (AI-assisted entry).

## 1 January 2027 — AI-assisted full wrist assembly roundtrip

Reopened the full local 524-occurrence mechanical assembly and verified 562 closed valid solids. Repeated all 25 local wrist fit comparisons on the reopened assembly with zero positive overlap; the directly measured bearing-pair gap is 0.28 mm nominal. Local source trim changes were mapped to the original free boundaries and sampled at 128,640 points. This is digital evidence only: retention, strength, manufacturing fit and full motion remain open. All owned wrist bearings are retained. The [engineering log section 19](ENGINEERING_LOG.md#19-reopened-wrist-assembly-and-localized-trim-differences-2027-01-01-ai-assisted-digital-development) documents the exact results and new gripper fit investigation. Owner time: not added (AI-assisted entry).

## 1 January 2027 — AI-assisted recovery of wrist differential output

![Recovered native CAD gears: amber output bevel and blue side gears at source poses, not a qualified mesh](images/Wrist_Differential_Recovery_Diagnostic.jpg)

Found the original 80-tooth output bevel missing from the previous local transfer and recovered its exact source frame and closed native geometry. Independent native trim and topology checks passed at documented kernel tolerances. Testing the recovered gear in the original pose identified two genuine gear mesh overlaps rather than silently retaining an incomplete differential. The six existing gripper bearings also passed 59 targeted nominal digital fit comparisons with the reversible replacement plate. Retainers, conjugate gear mesh, manufacturing tolerances and motion have not been qualified. See [engineering log section 20](ENGINEERING_LOG.md#20-recovered-original-transverse-bevel-and-verified-actual-wrist-mesh-conflict-2027-01-01-ai-assisted-digital-development) for findings and next tests. Owner time: not added (AI-assisted entry).

## 1 January 2027 — AI-assisted matched wrist differential prototype

![Actual local native CAD of the joined matched 80T and 92T gears](images/Wrist_Matched_Bevel_Prototype.jpg)

Created complementary spherical-involute bevel rims from a shared apex and retained the original bearing/tool mounting regions in three separate valid joined gears. A second independent STEP reimport found zero differences in the protected source and functional tooth regions, and all 50 exact installed neutral fit comparisons reported zero positive overlap. Both real neutral mesh conflicts in the previous prototype are absent. Positive pulley drive, bearing capture, tolerance, strength and motion remain open. See [engineering log section 21](ENGINEERING_LOG.md#21-matched-wrist-bevel-prototype-with-preserved-mounting-regions-2027-01-01-ai-assisted-digital-development). Owner time: not added (AI-assisted entry).

## 1 January 2027 — AI-assisted indexed six-bearing gripper retainers

![Actual CAD, upper view of the revised gripper plate and six owned bearings](images/Gripper_Indexed_Keepers_Top.jpg)

![Actual CAD, reverse view showing four of the indexed keeper tabs](images/Gripper_Indexed_Keepers_Bottom.jpg)

Designed six individual anti-rotation retainers using five actual fastening axes rather than drilling overlapping holes. The initial plate failed STEP reimport despite valid native geometry; a separate prismatic replacement option resolved the transfer fault by retaining 12.592 mm³ of internal relief material across 16 small locations. Reopened the complete 22-occurrence package as valid solids and repeated 90 exact nominal fit comparisons with no positive interference. The relief changes, fit limits and pending physical, motion and tool-access validation are in [engineering log section 22](ENGINEERING_LOG.md#22-six-bearing-gripper-indexed-retainers-and-solid-transfer-correction-2027-01-01-ai-assisted-digital-development). Owner time: not added (AI-assisted entry).

## 1 January 2027 — AI-assisted elbow encoder mounting

![Actual local CAD showing the hollow J3 bridge, fixed collar and sensor board](images/J3_Encoder_Bridge_Front.jpg)

![Reverse view of the actual local J3 bridge and cross-bolted interfaces](images/J3_Encoder_Bridge_Rear.jpg)

Added the stationary encoder support around the existing elbow drive, using a hollow tube and removable cross-bolted tenons rather than modifying the original link. Four screw-direction configurations passed 332 exact nominal checks including static tool envelopes; the resulting full local module independently reopened as 101 valid named solids and passed 241 exact nominal interference comparisons. Collar retention, dynamic travel, wiring and physical qualification remain open. The J2/J4 collar alternatives were rejected for actual collisions rather than waived. See [engineering log section 23](ENGINEERING_LOG.md#23-j3-stationary-encoder-bridge-with-cross-bolted-tenons-2027-01-01-ai-assisted-digital-development). Owner time: not added (AI-assisted entry).

## 1 January 2027 — AI-assisted current wiring cross-reference

Reconciled 60 proposed board-to-board conductors (120 endpoint labels) across 14 harness IDs using the five current native PCB pin maps. The newer separated-driver architecture is now explicitly distinguished from the historical integrated-motor schedule. Added the [active wiring index](../electronics/ACTIVE_WIRING_INDEX.md), [machine-readable pin-to-pin schedule](../electronics/Active_Board_To_Board_Wiring.csv) and linked the latest verified mechanical CAD views in the README. This is a document and pin-map comparison, not physical continuity, complete harness CAD or commissioning; motor power, driver-side, independent stop, retained-load protection and moving cable details remain open. Owner time: not added (AI-assisted entry).

## 1 January 2027 — AI-assisted J4 paired encoder support

![Actual local J4 CAD from the independently reopened assembly](images/J4_Encoder_Paired_Bridge.jpg)

Replaced the obstructed full collar concept with two open parent-link saddles, a hollow bridge, revised rail adapter and three removable cross-bolted tenons. All eight screw-direction configurations passed 1,524 exact nominal comparisons, including static service envelopes. The full local encoder package independently reopened as 109 valid named solids and passed another 354 exact nominal fit comparisons. The first rail collision was corrected rather than waived. Positive axial retention, dynamic travel, wiring and physical qualification remain open. See [engineering log section 24](ENGINEERING_LOG.md#24-j4-paired-stationary-encoder-support-and-cross-locked-bridge-2027-01-01-ai-assisted-digital-development) for geometry choices and calculations. Owner time: not added (AI-assisted entry).

## 1 January 2027 — AI-assisted driver harness and budget recheck

Cross-referenced the current command connectors to the two external stepper-drive families using manufacturer documents. Recorded 54 additional prospective command, branch-power and phase conductors separately from the 60 native board-to-board connections, with revised driver and motor color/revision warnings in the [external harness review](../electronics/EXTERNAL_DRIVER_HARNESS_CANDIDATE.md). A lower-cost 24 V supply candidate reduces the partial essential cash screen by $5.86, but its $335.96 subtotal and historical gross benchmark of $731.38 remain above the $315 cap before missing items. [Cost screen](../electronics/BUDGET_COST_DOWN.md). No hardware wiring, physical continuity, purchase or safety validation was performed. Owner time: not added (AI-assisted entry).

## 1 January 2027 — AI-assisted shoulder encoder support

![Actual local J2 encoder support, front view](images/J2_Encoder_Bridge_Front.jpg)

![Actual local J2 encoder support, reverse view](images/J2_Encoder_Bridge_Rear.jpg)

The original split collar hit the shoulder link, so investigated two existing inside-facing bores and designed separate annular tabs with a hollow route and three removable cross-bolted connections. All 72 actual bridge/rail/fastener direction combinations passed 11,160 exact nominal comparisons, including static retention-tool reserves. The full local module independently reopened as 95 unique valid solids and passed 256 exact nominal fit checks. The annular tabs must still be positively attached to the original parent; source material, bore retention, dynamic travel and physical tests remain unresolved. [Engineering log section 25](ENGINEERING_LOG.md#25-j2-shoulder-encoder-inside-anchor-bridge-2027-01-01-ai-assisted-digital-development). Owner time: not added (AI-assisted entry).

## 1 January 2027 — AI-assisted integrated neutral CAD prototype

![Actual CAD render of the merged 883-occurrence neutral development model](images/Arm_Integrated_Neutral_Prototype.jpg)

Merged the independently screened shoulder, elbow, J4, matched-wrist and indexed gripper packages with the unchanged original arm geometry. The complete separate neutral local STEP reopened as **883 uniquely named valid solids**. All 1,021 targeted exact nominal comparisons involving the new or replaced components were repeated after reopening without positive interference or unresolved comparisons. The original-old pairs were not retested. The actual CAD visualization renders all occurrences, but one retained source face did not tessellate; this is a visualization limitation, not a claim of invalid solid geometry. The remaining feedback mounts, positive parent/wrist retention, motion, electrical and physical qualification remain open. [Engineering log section 26](ENGINEERING_LOG.md#26-integrated-neutral-arm-development-snapshot-2027-01-01-ai-assisted-digital-development). Owner time: not added (AI-assisted entry).

## 1 January 2027 — AI-assisted optical feedback host reference

Developed a separate [host-only A/B/index optical acquisition reference](../firmware/optical-encoder-host-reference/) for a proposed 48-cycle, 192-count incremental reader. Independent host execution passed all 12 tests, including 20,000 simulated reversal/hold samples and explicit loss, malformed transition, index, startup, stale and rollover cases. Position is withheld until the simulated independently qualified reference event; optical health is explicitly versioned separately from the existing AS5600 magnetic protocol. This reference is not deployed firmware, not motor authority, and its assumed conditioned index timing and actual reader electronics still require validation. Owner time: not added (AI-assisted entry).

## 1 January 2027 — AI-assisted J6 optical reader mount

![Actual local J6 optical band and carrier](images/J6_Optical_Reader_Front.jpg)

![Actual local J6 optical reader bracket, reverse view](images/J6_Optical_Reader_Rear.jpg)

A radial optical feedback candidate avoids occupying the wrist's axial output. The first exported location was incorrect and genuinely interfered with a retained motor, so it was rejected. The corrected separate prototype independently reopened as 12 valid named solids in the actual wrist coordinate system and passed 107 exact nominal comparisons against the integrated neutral arm and within the module. Positive attachment to the original carrier, optical contrast, electronics, index reachability, full motion and physical validation remain open. [Engineering log section 27](ENGINEERING_LOG.md#27-j6-radial-optical-feedback-mount-2027-01-01-ai-assisted-digital-development). Owner time: not added (AI-assisted entry).

## 1 January 2027 — AI-assisted J5 magnetic target bridge

![Actual CAD of the independently reopened J5 magnetic target bridge and sensor node](images/J5_Magnetic_Target_Front.jpg)

![Actual CAD of the carrier-facing side of the J5 magnetic target bridge](images/J5_Magnetic_Target_Rear.jpg)

The original wrist carrier's existing two opposite bore stations were chosen for a separate target bridge. The first twelve configurations interfered with retained gear hardware or the low-side projecting center; a 0.5 mm spacer at each selected land resolved the measured center conflict. All four corrected orientations passed 188 exact nominal comparisons. The selected 82-component local package independently reopened with 162 exact comparisons clear. An initial stationary route screening also found an outward 22 mm return corridor with 18 nominal variants clear, but actual stationary rail connection and positive retention remain in development. [Engineering log section 28](ENGINEERING_LOG.md#28-j5-magnetic-target-bridge-and-stationary-return-2027-01-01-ai-assisted-digital-development). Owner time: not added (AI-assisted entry).

## 1 January 2027 — AI-assisted J1 mounting and original reducer interference review

![Measured J1 upper-disc roller overlaps before and after a provisional exterior phase correction](images/J1_Cycloidal_Phase_Intersections.svg)

The base attachment alignment passed in a provisional −5.454545° downstream clock. The original output pin entered a narrower bore before its shoulder; correcting the axial step cleared 708 nominal exact comparisons across six sleeve/pin layouts. A subsequent independent native audit found seven real intersections between the original upper cycloidal disc and the peripheral rollers. Rotating only the outer profile while retaining seven original interior openings cleared all eleven roller comparisons, but an upper bearing overlap remains, so the candidate is not released. All-stage checking, retention and actual motion remain open. [Engineering log section 30](ENGINEERING_LOG.md#30-j1-base-output-alignment-and-cycloidal-phase-investigation-2027-01-01-ai-assisted-digital-development). Owner time: not added (AI-assisted).

**Follow-up — J1 bearing-seat clearance:** Two exterior phases with six localized clearance combinations each cleared all fifteen nearby-part comparisons and all eleven rollers while preserving the six output windows. This is a nominal digital fit, not an approved bearing tolerance or preload. The independent triangle-volume comparison agrees closely with the intended phase-only change, but native analytic volume methods still disagree; both measurements and the actual flange dimensions are recorded in the engineering log. The six-stage conditional screen is running. Owner time: not added (AI-assisted).


## 1 January 2027 — AI-assisted all-stage cycloidal static repair

![Exact source versus corrected individual static reducer comparison](images/All_Stage_Cycloidal_Static_Audit.svg)

All twelve individual reducer disc candidates across six stages passed their exact neutral fit comparisons. Six outer profiles were corrected independently of the interior apertures, and ten inherited flange-seat conflicts were locally relieved. The final screening totals 194 nearby-part comparisons, plus 132 explicit roller comparisons, all clear; the original 42 roller and ten bearing intersections are recorded for comparison. Differential mesh-volume evidence supports the phase-only correction, but native absolute analytic integration remains inconsistent, and total assembled travel, installation and physical fit remain unverified. [Engineering log section 30](ENGINEERING_LOG.md#30-j1-base-output-alignment-and-cycloidal-phase-investigation-2027-01-01-ai-assisted-digital-development). Owner time: not added (AI-assisted).

**Follow-up — base motion and combined neutral design:** The corrected pair passes 442 stage-local exact checks at 13 sampled ideal input positions; full joint motion and reduced exterior ligament strength remain unresolved. Added the individually validated J5 target and J6 reader packages to the 883-component Trial80 reference, substituting twelve corrected discs for twelve original positions. All 463 exact combined new/retained and new/new neutral comparisons cleared in the 977-component design. This is an offline static check, not manufacture or proof of actual powered operation. Owner time: not added (AI-assisted).


## 1 January 2027 — AI-assisted independent CAD checkpoint and host input validation

![Actual integrated 977-component neutral CAD checkpoint](images/Arm_Integrated_Neutral_Trial109.jpg)

The separate local neutral assembly independently reopened with 977 valid named solids, all 463 repeated new/replaced exact interference comparisons clear, and all twelve revised disc two-way native shape-difference witnesses passing. The rendering uses actual CAD geometry (one inherited face lacked visual tessellation); the stationary cabinet is documented separately. This is not the final official Onshape export, and full motion, wire routing, fastener and load qualification remain open. Separately the [functional field input host observer](../firmware/field-input-host/VALIDATION.md) passed eight test groups and an independent exhaustive 262,144-vector synthetic mapping check. That code is isolated from actual GPIO/I²C and does not command motion. Owner time: not added (AI-assisted).


**Follow-up — J5 retention checkpoint and base motion (AI-assisted):** Independently reopened the expanded 986-component offline model with the cross-bored stationary return and two conditional M3×8 parent anchors. All 54 repeated new/changed exact neutral comparisons cleared. The two narrower base-disc/sleeve candidates each completed 13 sampled ideal local motion poses (884 comparisons total). Both clear; the balanced R6.50/R4.75 pair is preferred conditionally as it preserves a larger sleeve section. The [HOME trace diagnostic](../firmware/home-reference-host/README.md) passed 17 host test groups; production referencing and physical qualification remain open. No Onshape changes; eventual transfer must use a separate assembly copy. Owner time: not added (AI-assisted).

**Follow-up — verified base-closure checkpoint (AI-assisted):** the expanded 1,028-component offline arm independently exports and reopens with 1,028 unique valid solids. The matched narrower base discs, integral-headed pin capture, rephased downstream group and nominal replacement flange screw/spacer envelopes pass 269 repeated exact and 24 driver-fixture geometric comparisons. This is a neutral geometric development checkpoint, not full motion or physical validation. The original Onshape assembly remains unchanged. Owner time: not added (AI-assisted).


**Follow-up — five reducer motion screens and supply review (AI-assisted):** Each remaining stage passed 13 sampled ideal local input angles, 2,210 exact clearance comparisons total. Verified actual roller solids and prospective sleeve envelopes separately. Full coupled movement, carrier retention and load tests remain open. A separate power review caught the identical mating connectors on 5 V and 24 V inlets; these must be physically distinguished before release. Integrated-motor alternatives were compared but not selected. Owner time: not added (AI-assisted).


![Actual Trial120 neutral CAD model; offline](images/Arm_Integrated_Neutral_Trial120.jpg)

The 1,028-occurrence CAD view above is rendered directly from the independently reopened offline STEP. It is not a photograph or final Onshape export. One inherited face did not tessellate for rendering; the exact underlying solid passed validity checks.


**Follow-up — connector-keying and retention checks (AI-assisted):** Three editable native KiCad candidates independently pass ERC, DRC, connectivity, and parity; 851 baseline pin assignments match. [Archive and calculations](../electronics/CONNECTOR_KEYING_REVISION.md) preserve the actual digital evidence. Revised field return stitching and original copper isolation corridor; physical fit and wiring qualification remain open. J3 has 40 clear rib-fork candidates; J4 fork variants and direct wrist gear fastening have unresolved mechanical retention issues and need alternative designs. Original Onshape unchanged. Owner time: not added (AI-assisted).


**Follow-up — J2 and cabinet integration (AI-assisted):** The updated offline arm reopens with 1,032 valid solids; all 78 repeated J2 near checks clear. The separate cabinet reopens 735 valid occurrences including three actual keying-board substrates, revised mating envelopes and two provisional cable sleeves; 203 repeated exact changed comparisons clear. Larger release-access reserves still conflict, so the nominal cabinet checkpoint is not an approved build. Owner time: not added (AI-assisted). Original Onshape assembly stays unchanged.


**Follow-up — wrong-axis wiring acceptance (AI-assisted):** A separate [host-only six-axis identity matrix and mock](../firmware/axis-identity-host/VALIDATION.md) passes twelve test groups, including 5,760 synthetic permutations. Physical identity requires an independently observed joint location, matching motor, switches and angle node. No physical verification or motion; owner time not added.


**Follow-up — J4 keeper revision (AI-assisted):** A clear static fork or lip is not necessarily a retention mechanism. Screened 48 reinforced lip variants against the original geometry, then separately tested virtual escape across 432 samples. Selected keyed removable brackets at station 95 and verified the actual rephased neutral assembly. Independent STEP reimport now contains 1,036 valid solids, with all 57 changed near-neighbor checks repeated clear. The sampled straight-Y restraint is only a nominal geometric witness, not a strength or physical assembly claim. [Engineering calculations](ENGINEERING_LOG.md). Original Onshape unchanged. Owner time: not added (AI-assisted).


**Follow-up — elbow withdrawal and wrist torque interface (AI-assisted):** 36 integrated elbow mounting shapes cleared static geometry, but 14 optimistic straight withdrawal paths for the two selected integral forks hit the original parent after small travel. The original collars alone released laterally through 15 mm. Switching to a detachable keyed fork design rather than treating a stationary fit as a buildable mechanism. Separately, both wrist pulley clones with four integral drive dogs each passed the geometric fit screen: 18 exact changed-neighbor checks clear and minimum gear gap 0.149 mm. Axial restraint still requires a separate solution, especially on the lower gear. [Engineering evidence and limitations](ENGINEERING_LOG.md). No changes to the original Onshape assembly or owner hours added (AI-assisted).


**Follow-up — detachable elbow fork and low wrist stop (AI-assisted):** Separate fork cartridges withdraw in sampled +Y motion to 15 mm, and six keyed fastener candidates clear nominal fit, driver-access and screw-omitted withdrawal checks. Four combined lower-wrist shoulder sectors in the new pulley clone show a sampled relative axial stop at +0.075 mm while the original pulley support remains unqualified. The integrated offline Trial141 independently reopens as 1,040 valid solids. Repeated checks preserve two pre-existing belt-envelope overlaps, with explicit zero new added-material overlap; this is not full motion or belt-engagement qualification. [Engineering evidence](ENGINEERING_LOG.md). Owner time not added. The original Onshape assembly is unchanged by explicit owner direction.


### 1 January 2027 — offline digital review checkpoint (AI-assisted, no owner time added)

The AI-assisted engineering pass integrated the independent wrist thrust-retention candidate into the full original-derived assembly, after the local keyed-liner checks and a full-assembly check revealed that replacing the older housing would accidentally refill two previously added J5 screw reliefs. The final approach retained those features and fused only the new support stock. The independently reopened model contains 1,042 valid named solids, with 74 new/changed clearance comparisons clear and the previous 84 repeated (two unchanged inherited belt-envelope overlaps; no new overlap). The separate cabinet retains 735 validated geometric occurrences. The image shows actual CAD, not a physical build. The electronics, firmware, budget and physical-release limitations are in the [handoff checklist](DIGITAL_HANDOFF_CHECKLIST.md); the original Onshape assembly is untouched and its final incorporation/export is deferred at owner direction. No physical, owner hands-on or powered test hours are attributed to this work.

![Actual offline neutral development CAD, Trial148](images/Arm_Integrated_Neutral_Trial148.jpg)
