# HOME reference qualification | offline evidence

**No safety credit or motion permission.** This Python package classifies one synthetic attempt on one axis. It has no device access, controller binding, actuator output or deployment step. All upstream files here are isolated copies.

Run `python -B run_host.py` from this folder with Python 3.10+ and the standard library. The runner checks three upstream Git blob IDs before importing the tests. Preserve LF endings on those files. The recorded Python 3.12.10 run in [results.txt](results.txt) passed eight upstream and nine new test groups, then all 262,144 decoder combinations and three upstream recovery sequences. Exhaustive coverage applies only to the 18-bit decoder.

## What breaks with direct mapping

Reviewed [LucasDo2/Robotic-ARM at a6c37d3fea8b](https://github.com/LucasDo2/Robotic-ARM/tree/a6c37d3fea8b40e1517526f43f8b1f27a18039f2/) via GitHub. The [field candidate](https://github.com/LucasDo2/Robotic-ARM/blob/a6c37d3fea8b40e1517526f43f8b1f27a18039f2/electronics/FIELD_SWITCH_CANDIDATE.md) assigns HOME/MIN/MAX to normally closed loops. An open contact and a broken wire both read high. See the [observer contract](https://github.com/LucasDo2/Robotic-ARM/blob/a6c37d3fea8b40e1517526f43f8b1f27a18039f2/firmware/field-input-host/README.md), [validation](https://github.com/LucasDo2/Robotic-ARM/blob/a6c37d3fea8b40e1517526f43f8b1f27a18039f2/firmware/field-input-host/VALIDATION.md), [original tests](https://github.com/LucasDo2/Robotic-ARM/blob/a6c37d3fea8b40e1517526f43f8b1f27a18039f2/firmware/field-input-host/test_field_inputs.py) and [exhaustive check](https://github.com/LucasDo2/Robotic-ARM/blob/a6c37d3fea8b40e1517526f43f8b1f27a18039f2/firmware/field-input-host/review_exhaustive.py).

1. The [observer](https://github.com/LucasDo2/Robotic-ARM/blob/a6c37d3fea8b40e1517526f43f8b1f27a18039f2/firmware/field-input-host/field_inputs.py#L146-L154) retains the raw HOME mask on a healthy open sample, requests diagnostics and makes [valid](https://github.com/LucasDo2/Robotic-ARM/blob/a6c37d3fea8b40e1517526f43f8b1f27a18039f2/firmware/field-input-host/field_inputs.py#L43-L45) false. Even a stable HOME high remains invalid.
2. [Controller::tick](https://github.com/LucasDo2/Robotic-ARM/blob/a6c37d3fea8b40e1517526f43f8b1f27a18039f2/firmware/arm-s3/main/controller.cpp#L133-L160) calls [check](https://github.com/LucasDo2/Robotic-ARM/blob/a6c37d3fea8b40e1517526f43f8b1f27a18039f2/firmware/arm-s3/main/controller.cpp#L32-L46) first. With other prerequisites satisfied, directly assigning that validity causes Fault::Input before Seek can see the opening. A simultaneous limit could likewise be masked by the earlier input fault.
3. Conversely, substituting transport health alone would let [homeTick](https://github.com/LucasDo2/Robotic-ARM/blob/a6c37d3fea8b40e1517526f43f8b1f27a18039f2/firmware/arm-s3/main/controller.cpp#L70-L85) zero position and set the bit on a due Latch tick with HOME high, including a wire break. The Python test projects these branches separately. A direct-mapped session already faulted in Seek cannot reach Latch. No integrated adapter was assumed or C++ executed.

## Model contract

[qualification.py](qualification.py) uses the unchanged observer for source, pair ID, status, byte count, chronology, rail and raw masks. Only baseline uses all-closed validity. The model never clears an upstream diagnostic to accept an edge. The [tests](test_qualification.py) use this synthetic sequence for each axis.

| Samples | Selected HOME | Required evidence |
| --- | --- | --- |
| 1–2 | closed | All closed twice and explicit acknowledgement on sample 2 |
| 3–6 | closed twice, open twice | Seek, then Backoff |
| 7–10 | open twice, closed twice | Backoff, then Latch |
| 11–14 | closed twice, open twice | Independent datum away twice, then at mark twice |

A phase requires two prior-level samples before the first change and two consecutive changed samples. An early edge, reversal during confirmation, another HOME, or any MIN/MAX rejects the entire attempt. Startup open is deliberately rejected, so the controller's Clear branch is outside this model. No phase implies direction or actual travel. The only positive result is a transient diagnostic verdict at sample 14. A subsequent observation cannot extend it. A rejected object cannot recover. Start a new attempt with a trusted current epoch and repeat baseline.

One monotonic nonwrapping test clock per attempt. Maximum oldest age 5 ticks, U1 to U2 skew 1 tick inclusive, attempt expires at 40 ticks. Poll during silence. These numbers are arbitrary. The upstream observer separately tests wrap. The model requires verified configuration on both devices for the session epoch on every pair. A reported reset changes epoch even if defaults match. A hidden reset or relabelled cached data may escape detection.

The datum must independently attest position on every Latch sample for the same axis, session, acquisition and within the U1–U2 capture interval. It cannot be inferred from HOME, repeated samples, elapsed time or commanded steps. Identical final raw histories without that evidence both fail. A qualified mark can corroborate position even if a wire coincidentally breaks there. It cannot prove contact integrity. Independence, calibration, actual position, configuration verification and epoch detection are injected assumptions, with no physical implementation here.

## MCP23017 interpretation

[Microchip MCP23017/MCP23S17 data sheet DS20001952, Table 3-1 and §3.2.1](https://ww1.microchip.com/downloads/aemDocuments/documents/APID/ProductDocuments/DataSheets/MCP23017-Data-Sheet-DS20001952.pdf#page=13) and [register definitions](https://ww1.microchip.com/downloads/aemDocuments/documents/APID/ProductDocuments/DataSheets/MCP23017-Data-Sheet-DS20001952.pdf#page=16) describe the assumed layout. With IOCON.BANK=0, GPIOA/B are 0x12/0x13. BANK=1 places them at 0x09/0x19. The fixture accepts only BANK=0, SEQOP=0 (incrementing sequential access), IODIRA/B=0xFF and IPOLA/B=0x00 for inputs without inversion. BANK=0 byte mode has special A/B toggling, so rejecting SEQOP=1 is a fixture choice. Correct-looking bytes alone do not verify configuration or exclude a reset.

The two bytes per device carry one timestamp. Neither within-device timing nor simultaneous capture across devices is proven. U2 GPB3 low is only a rail indication. Physical polarity, wiring, bus behavior, voltage, contact bounce, welded contacts, true timing windows, mechanical repeatability, independent stopping and gravity retention remain unverified. No firmware, hardware, PCB or CAD changes.
