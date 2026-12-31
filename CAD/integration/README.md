# CAD integration
These neutral STEP/B-rep prototypes preserve the original visible B1 assembly and show the revised hardware with editable geometry. They are not a parametric feature history; use the original Onshape source for native editable features. Component trials use manufacturer-dimensioned packaging proxies where exact vendor CAD was unavailable. Do not interpret keep-out volumes as manufactured parts.

- Trial01: five measured NEMA17 packaging envelopes; four clear at neutral, base collides (superseded by Trial02).
- Trial02: 300 mm HTD5 belt base relocation, replacement housing, motor/pulley proxy, screws and washers; neutral retained-source swept envelope support documented, full motion still open.
- Trial03: D-shaft-to-hex pulley adapter and retention hardware, native fit screening.
- Trial05: registered shoulder spacer and revised input coupler. Candidate pair intersections clear.
- Trial06: motor screw/washer seating audit and accepted additions. Remaining locations held pending seat/access review.
Refer to the paired fit JSON and engineering log. No fabrication approval or load rating.

All STEP trial solids are in [6DOF_Integration_Trial_Models.step.zip](6DOF_Integration_Trial_Models.step.zip). Extract to a CAD workspace. Editable generator scripts are in [source/](source/); they expect the project directory and baseline archive extracted to baseline/ and OpenCascade Python 8, using the original local shape data. Design source remains separate from the original native Onshape workspace.
