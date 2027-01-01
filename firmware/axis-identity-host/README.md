# Six-axis identity review | proposed only

**0 of 6 physical channels verified.** The [matrix](matrix.csv) is an expectation table. No mounting, cabling, phase orientation, flashed image or mechanical output was observed. This offline comparison has no equipment interface or control authority. It establishes neither operational readiness nor safety.

## Why the independent location matters

A straight-through detached J2 loom and a straight-through J3 loom can each pass continuity and still trade destinations. If labels, command, switches and diagnostic identity all move together, even six distinct IDs can look correct. A fixed mechanical reference external to those labels is required.

The [reviewed sources](sources.md) include five pin maps matching the index blob IDs. All 200 inventory positions matched their board reference, pin and net. Applying the five documented family changes to 52 headers reduces the sum of n(n-1)/2 from 210 to 179. There are 12 XH-4 command headers and 12 PH-4 private link headers, each group contributing 66 pairs. XH-3, PH-3 and VH-4 contribute 15 each, XH-8 and ZH-4 one each. These are nominal unordered header comparisons, including intended pairs. They do not measure physical interchangeability or predict failure probability.

## Reading the matrix

- Site names and DRV-n tags are proposed review identifiers. Establish each location against a fixed mechanical datum and independent component record. J5 and J6 name differential input channels only. Their actuator slots, sensed output axes, switch locations, coupling and direction need independent mechanical reconciliation. Equal channel numbers are a proposed association.
- C is the ESP32-S3 carrier and D the command interface. CMD-n covers the indexed logic path. D.J10n pins 1/2/3/4 correspond to STEP/ground/DIR/ground at the matching carrier header. D.J20n pins 1/2/3 are 5V_OPTO/PUL sink/DIR sink. The arrow across D denotes channel association through circuitry. The external schedule reuses CMD-n for the driver segment. Distinguish it by board and connector. J2 alone proposes DM556T V4.0 with a local PUL+ and DIR+ split. The other five propose DM320T. Driver terminals and MTR-n phase leads remain candidates.
- F is field input. Pin 1 is the protected 24 V trunk with proposed fanout to three COM contacts. Pins 2/3/4 are HOME/MIN/MAX normally closed returns. U1/U2 show the corresponding logical expander inputs. The common feed alone cannot identify a trunk. Record each contact separately.
- A is the cabinet angle board, Nn the individual node instance. Each private link uses pins 1/2/3/4 for protected 5 V, return, A and B. NODE_ID equal to channel number is the proposed build assignment. The default build is silent. Reply capability depends on ALLOW_REPLY=1 and NODE_ID in 1 through 6. No image was compiled or queried here. A reply alone cannot establish where a sensor is mounted.

## Evidence contract for review

Retain a separate record for each independent observed_site with datum, asset identifiers, observer, date and measurement references. Keep label text separate. Require evidence tying the command pair and both board endpoints to the particular driver, its phase lead and motor_site. Require distinct home_site, min_site and max_site observations tied to the individual physical contacts and their return paths. Require the cabinet port, node serial, node_site and matching build record for compiled_id. Reject missing, duplicated or contradictory assignments. Leave unresolved sites unverified.

The mock compares normalized strings and integer IDs only. Each site field represents a separately established observation using the proposed site vocabulary. The test fixture simulates those values. Copying expected values into observations destroys independence. Software cannot detect fabricated evidence or a shared error in the reference itself.

## Reproduce

From this folder run `python -B -m unittest -v` with Python 3. No external packages are required. The 11 tests cover a reordered valid set, J2/J3 command and switch swaps, angle crossing, duplicate ID, wrong mount with correct ID, missing fields and rows, a coordinated swap with and without independent location, duplicate site, motor/contact displacement and invalid ID type. An empty issue list means agreement of the supplied synthetic records only.
