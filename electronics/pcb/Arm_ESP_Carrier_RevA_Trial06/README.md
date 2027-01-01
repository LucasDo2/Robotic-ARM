# ESP32-S3 DevKit carrier Rev A — Trial06

**Editable, digitally verified prototype only; not released for fabrication or powered operation.** Actual 73.5 x 60.4 mm two-layer carrier with 20 functional nets, 198 tracks, 8 vias, two filled GND zones. Native KiCad ERC/DRC/unconnected/parity reports zero findings under their listed checks; the independent audit matches 85/85 pin assignments. Trial06 names the checked copper revision; the native schematic retains its Trial02 title.

Open Arm_ESP_Carrier_RevA.kicad_pro with KiCad 10 and the local symbol/footprint tables. [Engineering note and limitations](ENGINEERING_NOTE.md), [native DRC](DRC_Routed_Trial06.json), [native ERC](ERC_Trial06.json), [pin audit](Native_Trial06_Pin_Audit.json), [pin map](pin_map.csv), [power rail screen](PowerRail_Width_Screen.json), [native copper SVG](Arm_ESP_Carrier_RevA_Top_Trial06.svg), [board-only STEP](Arm_ESP_Carrier_RevA_Substrate_Trial06.step).

The carrier accepts regulated external 3.3V only. Do not use USB and external power simultaneously. Six connectors route STEP/DIR/GND to the separate command board; status and I2C signals require conditioned low-voltage inputs. Stop, gravity retention, feedback, power and hardware qualification remain independent gates. Nothing here approves physical operation. The board-only STEP is PCB mechanical evidence, not the arm's official Onshape assembly.

[Public-review metadata changes](PUBLIC_REVIEW_METADATA.json) removed external unverified spreadsheet URLs from footprint descriptions and host path from netlist; independent pad audit rerun unchanged. [Third-party notices](THIRD_PARTY_NOTICES.md).
