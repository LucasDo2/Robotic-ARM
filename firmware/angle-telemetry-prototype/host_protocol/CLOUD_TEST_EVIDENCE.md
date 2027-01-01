# Independent host compilation and protocol test evidence

AI-assisted digital verification, 2027-01-01 UTC. Source published commit ece904257ed0b363619a1479cafdc67f552740c8 was independently fetched by SHA and compiled with GCC Debian 14.2.0-19, Python 3.12.16. The original C++ test failed at line 63: attempt(l,102,0)==Result::stale (exit 1). Previous watermark 0x89abcdf0 to 0 yields unsigned modular distance 0x76543210, which is strictly between 0 and 0x80000000; therefore fresh under the documented half-range rule. No production header change was needed. Test now explicitly checks backward-by-one and exact half-range stale, then forward wrap fresh. Python reference adds independent high-watermark edge case.

Verified exact tested SHA-256:
- telemetry.hpp (unchanged) 485df688bb91cc355fae9f32ca9c3458cb5e8609618a89f32dc34f6579365db0
- tests.cpp ef7bda7a647f49f263baa5b17d35e99c261d0032f5d810ab81280d0b7e0bfd6a
- reference.py 27e5f4296495d8aaf5e5f0c38c6cb652bb894d262f968c2db889fdb38434138d

Independent commands and actual summarized stdout:
- GCC C++17 -Wall -Wextra -Wpedantic: PASS wire, link and sensor tests (exit 0).
- GCC C++17 -Wall -Wextra -Wpedantic -O2 -DNDEBUG: PASS wire, link and sensor tests (exit 0).
- GCC C++17 -g -O1 -fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer: PASS wire, link and sensor tests (exit 0 with ASAN_OPTIONS=detect_leaks=0:halt_on_error=1 and UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1). Initial leak-enabled invocation exited 1 because LeakSanitizer cannot run under the sandbox ptrace environment. No memory-leak test claim.
- Python reference: test_corruption, test_deadlines, test_flags, test_high_watermark_wrap, test_rejections, test_resealed, test_vectors, test_wrap_reset all ok. Ran 8 tests in 0.041s; OK (exit 0).

After exact tested source hashes were matched in project-staged copies, Windows Python independently passed all eight groups again (reference.log). All tests concern the prototype protocol or virtual devices; no connected hardware, motor output, electrical timing, calibration, real-time safety or firmware upload verified.
