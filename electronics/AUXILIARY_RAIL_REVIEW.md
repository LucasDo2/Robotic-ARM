# Auxiliary rail and power-connector review (AI-assisted, January 1, 2027)

**Design checkpoint only. Not released for fabrication or power-up.** The active [native endpoint inventory](Native_Connector_Endpoint_Coverage.csv) confirms a hazardous cross-mating possibility: cabinet J101 (protected 5 V) and field J301 (protected 24 V) both use JST VH-2, positive on pin 1; the 3.3 V carrier J301 also shares XH-3 with other signals. Require physically incompatible inlets, explicit unique mate assignments and verified protection before any powered use; labels alone do not prevent this error.

## Provisional capacity calculation

| Domain | Conditional known load | Capacity screening allowance |
|---|---:|---:|
| Regulated 3.3 V | Full load unknown; ESP32-S3 chip supply recommendation at least 0.5 A | 1.5 A |
| Protected 5 V command | 12 × (16 mA + 5 V / 2.2 kΩ) + 6 × 16 mA = 315.3 mA including future enable allocation | 0.5 A |
| Protected 5 V node links | 6 × 100 mA = 600 mA; combined high switch threshold 900 mA before tolerances | 1.5 A |
| Separate protected 24 V field sensing | 19 × (26.4 V − 0.9 V)/6.534 kΩ = 74.2 mA conditional upper calculation | 0.15 A |

Combined 5 V normal allocation with reserved enable inputs: 915.3 mA, or 1.2153 A substituting the node switch high thresholds. Source target 2 A with independent branch coordination. These aren't measured loads or protective trip settings; node caps, startup, cable and contact loss, return, transients, ESP/PHY load and alarm conditioning remain open. Field 0 V separation must not be defeated by a shared return.

[Espressif supply guidance](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html); [DM320T manual](https://files.omc-stepperonline.com/DM320T_user_manual.pdf); [DM556T V4 manual](https://files.omc-stepperonline.com/DM556T_V4.0.pdf). The 16 mA driver assumption and allowable positive signal tolerance require confirmation against the delivered revision before selection.

[TRACO THN 15WI datasheet](https://www.tracopower.com/products/thn15wi.pdf) screening: 2410 (3.3 V, 4 A), 2411 (5 V, 3 A), 2415 (24 V, 625 mA) at nominal temperature. Natural convection derating 2.5% per kelvin above 60°C gives 3 A / 2.25 A / 468.75 mA at 70°C, vs 1.5 A / 1.125 A / 234.375 mA at 85°C. The 5 V candidate fails the 2 A allowance at 85°C. This is functional isolation only, not a safety barrier or complete supply. Datasheet voltage protection tolerance and current limit do not alone protect downstream low-voltage devices; require coordinated protection and measured load/thermal margins. Combined conditional 18.55 W output allowance before conversion loss; no available capacity claimed for the motion bus.

Check the exact connector variant, wire gauge, crimp, pairing and temperature derating against manufacturer [XH](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf), [PH](https://www.jst-mfg.com/product/pdf/eng/ePH.pdf), [VH](https://www.jst-mfg.com/product/pdf/eng/eVH.pdf) specifications. Current work: eliminate cross-matable supplies in editable local PCB revisions and update corresponding mating plan. No purchase, PCB change or native verification yet in this review.


**Follow-up:** [separate native connector candidates and digital verification](CONNECTOR_KEYING_REVISION.md) now pass the native checks and all 851 baseline pin assignments. Actual connector installation, power distribution, enclosure fit and no-wrong-mating verification remain pending.
