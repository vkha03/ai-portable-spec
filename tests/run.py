"""Entry point for local verification and CI. No project checkout is modified."""
import sys
import unittest
from pathlib import Path

if __name__ == "__main__":
    sys.dont_write_bytecode = True
    here = Path(__file__).resolve().parent
    suite = unittest.TestSuite(
        unittest.defaultTestLoader.discover(str(here), pattern=pattern)
        for pattern in ("verify.py", "test_*.py")
    )
    results = unittest.TextTestRunner(verbosity=2).run(suite)
    sys.exit(0 if results.wasSuccessful() else 1)
