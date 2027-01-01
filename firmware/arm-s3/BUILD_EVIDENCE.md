# Mock-only ESP32-S3 target compilation — January 1, 2027

**Build succeeded; no device was connected, flashed or operated.** Entry point constructs a MockDriver and default-invalid Config; it has no real GPIO, motor, brake or command transport implementation. This is strictly a compile/link check of the mock prototype, not physical firmware qualification.

## Reproduction and source

The earlier long-path Windows PlatformIO environment failed at CreateProcess before C++ diagnostics. An independent review found 198 framework include paths totaling approximately 34,710 characters, consistent with the [Windows command-line limit](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-createprocessw). Copy the existing installed PlatformIO package cache and project into short local scratch paths; use the same PlatformIO Python environment, no downloads or flashing. With PLATFORMIO_CORE_DIR set to the short cache location run:

```sh
python -m platformio run -e s3_mock -j 1
```

Actual target build source bytes matched public Git blobs exactly:

| File | Git blob SHA |
|---|---|
| platformio.ini | 1e68cc738e6aa2d46b2b549f9c5be43f40999048 |
| main/main.cpp | 75698667b7a66d98ff43f8f8379c7b43c9e75464 |
| main/controller.cpp | f381978c0881a8e5b208022fde16fa35ecb95330 |
| main/controller.hpp | 6859dd499445d7ac69924d3f52b5f0b65b198b35 |

The tests directory is not compiled by this target; host checks are a separate evidence stream. The local historical test copy lacks one heartbeat assertion present in the current public tests. The exact current public test was therefore independently rebuilt in a cloud scratch environment; see below.

## Observed output

PlatformIO Core 6.2.0; espressif32@6.10.0; Arduino framework 3.20017.241212+sha.dcc1105b; Xtensa ESP32-S3 compiler 8.4.0+2021r2-patch5; esptool 4.5.1. Actual selected s3_mock ESP32-S3-DevKitC-1-N8 profile has 8 MB QD flash and no PSRAM; the final proposed N16R8 module is a separate hardware selection gate. No dependency download or upload target used. Compile/link/image generation returned SUCCESS, 54.11 seconds. RAM estimate 18,504 / 327,680 bytes (5.6%); flash 234,853 / 3,342,336 bytes (7.0%).

| Local output | Bytes | SHA-256 |
|---|---:|---|
| firmware.elf | 6,009,040 | b3a831284da5e7b3197671177708924a0ba1c7842d444c2e45357407ad8e894c |
| firmware.bin | 235,216 | d8bf003b706835e43662f88d6b2fb528c2f8378c9ae84b1553337ce8126c31db |
| bootloader.bin | 15,104 | 1776e4dd896a69d0a5c2e79957b0e2a88aa4129b1381d6478683515a1f6af343 |
| partitions.bin | 3,072 | 1d9cca96de0fe07ad7fc0648b9878ddecd9ce565e38b589ad20feA698ed4c80c |
| firmware.map | 9,540,503 | e833271f38649d9298d5a017206dfa297579e767b90a49c86f11b96f0c6e8498 |

These artifacts are local build evidence; editable source is published. No flash image is offered as an operational controller. Actual hardware choice, safe outputs, qualified stops and gravity retention, peripheral pin mapping, wiring, timing, coupled motion and bench testing are unresolved.


## Independent current public host test retest

The public test file Git blob `21732f9a9db98440e8e6b7d042f634bfcc70b711`, SHA-256 `c8a0057686c305e260e0406e592cd9ead765ac04df157590392db065cc24345b`, includes the heartbeat assertion before negative jog. Controller source and header match the Git blobs in the table above. Independent GCC Debian 14.2.0-19 builds ran in cloud scratch, not on the arm:

```sh
g++ -std=c++17 -Wall -Wextra -Wpedantic -Imain main/controller.cpp tests/test.cpp -o mock_tests
./mock_tests
```

Repeated with `-O2 -DNDEBUG` and with `-g -O1 -fsanitize=address,undefined -fno-omit-frame-pointer -fno-sanitize-recover=all` (ASan/UBSan, leak detection unavailable under the execution sandbox). All three exit zero with **PASS: 6 groups, 529 checks**; no compiler warnings or sanitizer findings reported. Configuration, home, motion simulation, interlocks, watchdog and rollers were exercised; no actual hardware or safety-rated behavior was tested.
