# Connector keying and native PCB revision — January 1, 2027

**Offline development only.** [Download the three editable KiCad candidates, pinned footprints, native checks, pin audits, and STEP substrates](pcb/Arm_Connector_Keying_Digital_Development_2027-01-01.zip). The archive contains 86 individually hashed payload files plus a readme and manifest; SHA-256 `98bb4f86611c6da7aaa43e4b96b7a50a938c1a9c617d355d3a58d3761ee37551` (994,909 bytes). Original board revisions remain available. This is not a released wiring plan or final Onshape design.

## Why the connector families changed

The original 52-header, 200-position inventory has 210 nominal same-family/count pairs. Two distinctly incompatible supply voltages shared VH-2; the external 3.3 V inlet shared XH-3 with command sinks; the field logic four-conductor interfaces shared XH-4 with axis command signals. Labels alone do not prevent incorrect mating.

| New candidate | Actual connector / cable mate | Preserved net order | Independent source pin, XML and PCB match |
|---|---|---|---:|
| ESP carrier Trial14H J301 | [Molex 43650-0315](https://www.molex.com/en-us/products/part-detail/0436500315), [43645-0300](https://www.molex.com/en-us/products/part-detail/436450300) Micro-Fit 3 | 3V3 / GND / GND | 93/93 |
| ESP carrier Trial14H J302 and field Trial10I J302 | [JST ZH](https://www.jst-mfg.com/product/pdf/eng/eZH.pdf) B4B-ZR / matching 4-position housing | 3V3 / respective logic GND / SDA / SCL | Included in 93 and 370 |
| Field Trial10I J301 | [JST GH](https://www.jst-mfg.com/product/pdf/eng/eGH.pdf) BM02B-GHS-TBT / GHR-02V-S | Protected field 24 V / FIELD_0V | 370/370 |
| Cabinet angle link Trial14 J101 | [Molex 39-28-1023](https://www.molex.com/en-us/products/part-detail/39281023), [39-01-2020](https://www.molex.com/en-us/products/part-detail/39012020) Mini-Fit Jr two-circuit | Protected 5 V / CAB_GND | 388/388 |

All three separate native revisions independently pass KiCad ERC, DRC, unconnected and schematic parity checks with zero findings; exact original-to-new CSV, schematic XML and PCB net assignments match **851/851 electrical pins**. Two nonplated Micro-Fit locator holes and two no-net GH mechanical lands are explicitly excluded from electrical pin count. Nominal like-family pairing count reduces to 179; remaining signal/axis/partial-insertion risks have not been physically tested, including the unique mixed-voltage command XH-5 supply. Actual housing, retention, wire, protection and mated fit still require verification.

## Routing rationale and checks

- Cabinet: rotate the separately sourced polarized Mini-Fit candidate 90° on its board and move its two existing routed endpoints. Native board pads are spaced 5.5 mm per the chosen library footprint; this is not a claim about mating pitch. Preserve protected 5 V and ground domain. Verify actual manufacturer drawing, tail clearance and mated envelope before release.
- Carrier: direct endpoint displacement collided with adjacent traces and locator holes; rejected 30-rule initial fit. A new 0.25 mm local routing pass plus separately tested two return stitches closed thermal islands; widen 11 of 13 supply segments to 0.40 mm, retaining 8.076 mm total at 0.25 mm near decoupling footprints. Final 222 tracks, 8 vias. Nominal 48.495 mm total supply-tree copper is not an actual worst-current path; validate voltage drop, startup and heating.
- Field: direct footprint shift failed 12 native rules. A reroute without the isolation corridor was rejected; two original native rule areas were restored in the local router and verified in the final board. Two short ground necks (total 0.575 mm) remain at 0.24 mm, above the unchanged 0.23 mm minimum after 0.25 mm caused a 0.1984 mm clearance near a different-net pad. Changing the inlet from through-hole to SMT left the rear field-return plane isolated; four deliberately connected field-return vias at (20,6), (42.65,40), (42.699,58), (42.65,79) mm restore its continuity. Final 765 tracks,109 vias. Keep field and logic returns separate; no safety-rated isolation or transient qualification implied.

The mixed 5 V and 24 V supply sources, suitable branch protection, grounds, actual current/thermal limits, mechanical connector/cable enclosure access, and required physical tests remain gates. No physical operation, purchase, fabrication or original Onshape incorporation. This archive doesn't yet replace the prior full-cabinet or full-wiring assembly as a released design.
