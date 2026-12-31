# CAD integration
These neutral STEP/B-rep prototypes preserve the original visible B1 assembly and show the revised hardware with editable geometry. They are not a parametric feature history; use the original Onshape source for native editable features. Component trials use manufacturer-dimensioned packaging proxies where exact vendor CAD was unavailable. Do not interpret keep-out volumes as manufactured parts.

- Trial01: five measured NEMA17 packaging envelopes; four clear at neutral, base collides (superseded by Trial02).
- Trial02: 300 mm HTD5 belt base relocation, replacement housing, motor/pulley proxy, screws and washers; neutral retained-source swept envelope support documented, full motion still open.
- Trial03: D-shaft-to-hex pulley adapter and retention hardware, native fit screening.
- Trial05: registered shoulder spacer and revised input coupler. Candidate pair intersections clear.
- Trial06: motor screw/washer seating audit and accepted additions. Remaining locations held pending seat/access review.
Refer to the paired fit JSON and engineering log. No fabrication approval or load rating.

All STEP trial solids are in [6DOF_Integration_Trial_Models.step.zip](6DOF_Integration_Trial_Models.step.zip). Extract to a CAD workspace. Editable generator scripts are in [source/](source/); they expect the project directory and baseline archive extracted to baseline/ and OpenCascade Python 8, using the original local shape data. Design source remains separate from the original native Onshape workspace.

## Full integrated pre-budget prototype — Trial15 (31 December 2026)

- [Download editable full assembly STEP Archive](Robotic_ARM_B1_Integrated_Prototype_Trial15.step.zip) (10,725,866 bytes; LZMA ZIP, test extraction CRC passes; use 7-Zip or Python 3 zipfile if the OS archive utility does not support LZMA). SHA-256: `7d66e67dba7899713611d5af77aaa22f5f23ba7ff5984836164dea25d138ced3`.
- [Updated modular STEP trials 07, 09, 10, 14 with paired fit reports](6DOF_Refined_PreBudget_Trials_07_09_10_14.step.zip).
- [Assembly manifest](Robotic_ARM_B1_Integrated_Prototype_Trial15.manifest.json), [native reimport and static harness summary](Trial15_validation_summary.json), [exact static harness intersection report](Trial15_harness_exact_neutral_audit.json), [actual render](../../docs/images/Integrated_Trial15_cover.png).
- 625 leaves, 661 solids, 11 named component groups plus root. Nine reimport validity flags, including eight inherited from original translation and one replacement base enclosure. All 25 swept cable-envelope solids are valid individually, but 121 positive-volume intersections remain (115 wire/wire pairs including common junctions; six terminal-rail intersections). Exhaustive dynamic validation and actual component qualification remain open.

**Historical candidate, not approved for build.** This integrated drive choice is now disqualified on budget: the six new motors alone list at $403.53 before shipping/tax against a revised $315 project cap. Re-select actuators/driver architecture and regenerate the enclosure/loom. Preserve the original Onshape native CAD. The source scripts reproduce the parts in sequence using extracted baseline and trial STEP files, route JSON, and the native PCB substrate STEP; Trial15 assembly is directly editable imported B-rep geometry, not a reconstructed Onshape feature tree. Do not use the model for purchasing or fabrication until both cost and engineering release gates pass.

## Cost-down candidates (separate from historical Trial15)
- [Trial16 NEMA17 envelopes](6DOF_CostDown_NEMA17_Trial16.step) and [exact fit reports](6DOF_CostDown_NEMA17_Trial16.fit.json). Original base motor center retained, inherited coupling overlaps remain on four other motors.
- [Trial17 NEMA23 shoulder registered adapter](6DOF_CostDown_Shoulder_Trial17.step) and [16-tolerance-corner audit](6DOF_CostDown_Shoulder_Trial17.fit.json). Zero native static overlaps at selected mating geometry; physical strength/torque/fit remain unqualified.
- [Updated cost-down BOM](../../electronics/BOM_Budget_Candidates.csv). No finalized under-cap full arm order list.

## Cost-down inherited coupling corrections: Trials 19–21

- [Editable native STEP ZIP + paired fit reports](6DOF_CostDown_Couplings_Trials19_20_21.zip), 290,137 bytes; archive CRC check passed.
- [Native verification summary](Trial21_native_verification_summary.json). Trial19 reimport: 20/20 valid solids; two non-wrist upper motor interfaces have zero retained and candidate overlaps, and all sixteen shaft tolerance corners per axis clear. Trial21 reimport: 13/13 valid wrist solids; zero exact retained-source and candidate-pair interferences at neutral after fitting the original hex spacer clocks and actual mounting-seat planes.
- [Trial21 full fit report](6DOF_CostDown_Wrist_Trial21.fit.json), [shaft contact investigation](Trial20_wrist_collision_localization.json), [source generators](source/).

This is a selected modular CAD trial, not a full-arm combined motion pass and not a fabrication or safety release. The fourth wrist mounting seat remains unsupported and requires a mechanically qualified retention solution; original source assembly invalid geometry and bearing interference require review. Original native Onshape remains preserved.
