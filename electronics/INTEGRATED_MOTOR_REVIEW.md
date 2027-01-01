# Integrated motor/driver alternatives (AI-assisted, January 1, 2027)

The [existing mixed candidate architecture](Arm_budget.md) is a $130.10 motor-and-drive benchmark, not a qualified production choice. Integrated motors could eliminate the motor-phase cable runs, but still need power, fault signals, compatible control, retention and new clearance checks.

| Candidate | Source snapshot | Conditional verdict |
|---|---:|---|
| [iCL42-06](https://www.omc-stepperonline.com/icl-series-nema-17-integrated-closed-loop-stepper-motor-0-6nm-84-96oz-in-20-36vdc-w-14-bit-encoder-icl42-06), 42 mm frame, 0.60 Nm holding, 20–36 V | $62.05 at quantity 5 | Longer than original, static torque below illustrative heavy elbow 2× targets (0.606/0.757 Nm). No verified 24 V loaded running curve. |
| [iCL57-23](https://www.omc-stepperonline.com/icl-series-nema-23-integrated-closed-loop-stepper-motor-2-3nm-325-71oz-in-20-50vdc-w-14-bit-encoder-icl57-23), 57 mm frame, 96 mm length, 2.3 Nm holding, 20–50 V | $79.93 | Conditional shoulder research only if reduction near 100:1 is verified. No qualifying 24 V running curve; longer package requires renewed fit. |
| [iSV57T-130S](https://www.omc-stepperonline.com/nema-23-integrated-easy-servo-motor-130w-3000rpm-0-45nm-63-73oz-in-20-50vdc-servo-motor-short-shaft-isv57t-130s), 0.45 Nm rated | $81.82 | Rated torque below the illustrative heavy-case 100:1 shoulder gravity demand (0.677 Nm), before acceleration and payload. |

The [gravity sensitivity](../docs/ARM_GRAVITY_AXIS_SENSITIVITY.md) is conditional on the actual reduction, efficiency and estimated masses. A holding or peak value is not a running rating or independent gravity retention. No motor is selected for powered operation. Manufacturer [iCL manual](https://files.omc-stepperonline.com/iCL_Series_User_Manual.pdf) was reviewed independently; fault behavior and delivered version must be confirmed before relying on retention or fault signals.

Five iCL42 and one iCL57 = 5 × $62.05 + $79.93 = $390.18, replacing $130.10 of present candidates. Partial cash $715.58, gross $1,111.00, preserving $395.42 owned replacement value. Even hypothetically free motors/drives leave $325.40 cash and $720.82 gross in the incomplete reconciled basket. Prices are snapshots before freight/tax, stock/location premiums, redesign, and other unpriced items. Motor sourcing alone cannot meet $315 gross. Retain the external-driver architecture as comparison only, and retain the independent stop, gravity retention and protective requirements. No orders or physical qualification.
