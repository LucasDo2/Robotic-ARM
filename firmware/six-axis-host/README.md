# Six-axis host simulation only

Build and run from this directory in PowerShell with a C++17 compiler.

    g++ -std=c++17 -Wall -Wextra -pedantic planner.cpp tests.cpp -o planner_tests.exe
    .\planner_tests.exe

With MSVC in a Developer PowerShell use

    cl /std:c++17 /EHsc /W4 planner.cpp tests.cpp /Fe:planner_tests.exe
    .\planner_tests.exe

A successful test run prints "Six-axis planner tests passed". Tests are independent of Controller.

## Calling update

Use one serial caller and a nondecreasing simulated microsecond clock. Each entry is -1, 0 or +1. Zero requests no new pulse. Initial direction low represents negative. Supply external input levels every call. Stop or hold true, rail_ok or permit false, or any rejection locks all axes and clears the queue and logical levels. A fault discards even unreported edges due at that sample. Previously returned history cannot be recalled. Treat the result state and level snapshots as authoritative on reset. No physical shutdown waveform is modeled.

Request manual rearm once with zero and valid inputs. Repeating it clears the plan and restarts the guard. Keep commands zero through an explicit zero sample at or after 250000 us. Only then submit motion. A regression preserves the prior clock high-water mark. The simulator knows only sampled inputs.

A command at T sets any changed directions immediately. Requested steps rise at T+10 and fall at T+20 us. Poll with zero to retrieve due events. A late poll returns timestamps for simulated history, never instructions to replay edges. Same-axis spacing is at least 20 us (50 kHz), or 30 us when reversing because direction is held 10 us beyond the falling edge. Different axes may overlap. A timing violation rejects the entire frame and latches a fault.

## Scope

No hardware approval or physical safety claim. The timing assumptions use the supplied five DM320T limits and a common conservative profile. Verify the exact DM556T revision separately. Six logical timelines do not implement six hardware channels on the four-TX ESP32-S3 RMT. No GPIO, RMT, flashing, real-time scheduling or actuator support is included. The model neither validates the 3.3 V command gate and 5 V opto sink circuitry nor provides independent permit, external stopping or load retention.
