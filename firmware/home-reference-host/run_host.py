"""Run from this folder with python -B run_host.py."""
import hashlib
from pathlib import Path
import runpy
import unittest

if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions for the exhaustive review")
    root = Path(__file__).resolve().parent
    for name, expected in {
        "field_inputs.py": "ad6549dcc4f30a7d2be3d0a592deb018a6917ed5",
        "test_field_inputs.py": "662f7256db1e2897227f96fcac0e275dc83bc13f",
        "review_exhaustive.py": "6febf9ac7a4082a131f63f435b37faf0c50969c9",
    }.items():
        data = (root / name).read_bytes()
        if hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() != expected:
            raise SystemExit("Upstream bytes differ: " + name)
    suite = unittest.defaultTestLoader.loadTestsFromNames(["test_field_inputs", "test_qualification"])
    if not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful():
        raise SystemExit(1)
    runpy.run_path(str(root / "review_exhaustive.py"))
