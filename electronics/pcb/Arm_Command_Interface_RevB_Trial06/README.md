# Arm Command Interface Rev B — Trial06

**Editable digital prototype only; not released for fabrication or powered operation.** This is the actual two-layer 128 × 72 mm native KiCad project, with 54 functional nets, 646 tracks, 58 vias and two filled GND zones. KiCad 10.0.9 reported zero ERC, PCB DRC, unconnected and parity findings with its listed ignored checks; independent CSV/XML/layout comparison is 258/258. The project is preserved with its provisional schematic title "B trial 01"; Trial06 identifies the checked routed revision.

- Open the .kicad_pro in KiCad 10, with the pinned footprint and symbol libraries next to it.
- [Engineering design note and limitations](ENGINEERING_NOTE.md)
- [Native ERC](ERC_Trial06.json), [native DRC](DRC_Routed_Trial06.json), [pin map audit](Native_Trial06_Pin_Audit.json), [pin map](pin_map.csv)
- [Actual board copper SVG](Arm_Command_Interface_RevB_Top_Trial06.svg), [native board-only substrate STEP](Arm_Command_Interface_RevB_Substrate_Trial06.step)
- [Provisional ESP32-S3 mapping](ESP32S3_Provisional_Command_Pins.csv)

The board only gates functional motor commands. No 24 V or mains inputs, no independent emergency stop, encoder/field feedback, brake control, or mechanical load retention. Raw digital validation does not establish safe operation. Verify actual driver input voltage/polarity and timing, external stop and power isolation, and physical hardware before operation. The STEP is a PCB substrate, not the official arm mechanical CAD.

[Public-review metadata changes](PUBLIC_REVIEW_METADATA.json) remove only unverified external spreadsheet URLs from footprint descriptions and the host path from netlist metadata. Geometry, connectivity and reported electrical results are unchanged; reports correspond to the original native check. [Third-party notices](THIRD_PARTY_NOTICES.md).