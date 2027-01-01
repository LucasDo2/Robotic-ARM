# Independent test verification — 2027-01-01

This is an AI-assisted development reference isolated from active firmware and hardware. No GPIO or actuator command path is included. Original source files produced in a separate Work review were independently read and executed using the local development Python interpreter, without modification.

- `python -B -m unittest -v`: 12 tests, 0.114 s, all passed.
- `python -B optical.py`: demonstrated reset/unreferenced null count, independently qualified reference zero, reverse wrap to 191, and stale null count.

The source files are unchanged from this independent execution:

- `optical.py`: SHA-256 `6e69009ef7b34867d9bf3efa1ab5b15e29181629c346343d7d8829b7a38cfa46`
- `test_optical.py`: SHA-256 `a287eb5a8f37349705a88893fd2fba0bfbac4e48d950749ccdc1ea7d22dba88c`
- `README.md`: SHA-256 `02a26c8f053b722a1eee6f82c8a51d3fb404ebb59c19b5a0ac7e1c19923384d5`

Actual index waveform, independent reference qualification, GPIO capture, electrical conditioning, timebase and transport are not implemented or tested. The proposed host snapshot version is not a released on-wire protocol. Do not treat this as production feedback, a safety function, or evidence of physical robot motion.
