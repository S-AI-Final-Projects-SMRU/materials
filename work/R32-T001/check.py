"""Focused regression check runner for task R32-T001.

Executes the relocated unittest regression suite in
python-all-attribute/test_vehicles.py and propagates test failures,
errors, zero discovered tests, or all-skipped runs via a nonzero
exit code.
"""

from pathlib import Path
import sys
import unittest

REPO_ROOT = Path(__file__).resolve().parents[2]
TEST_DIR = REPO_ROOT / "python-all-attribute"
TEST_FILE = TEST_DIR / "test_vehicles.py"


def main() -> int:
    """Discover and execute focused R32-T001 Car regression tests."""
    if not TEST_FILE.is_file():
        print(
            f"ERROR: Zero regression tests discovered; missing {TEST_FILE}.",
            file=sys.stderr,
        )
        return 1

    loader = unittest.TestLoader()
    suite = loader.discover(
        start_dir=str(TEST_DIR),
        pattern=TEST_FILE.name,
        top_level_dir=str(TEST_DIR),
    )

    discovered = suite.countTestCases()
    if discovered == 0:
        print(
            f"ERROR: Zero regression tests discovered in {TEST_FILE}.",
            file=sys.stderr,
        )
        return 1

    runner = unittest.TextTestRunner(stream=sys.stdout, verbosity=2)
    result = runner.run(suite)

    failures = len(result.failures)
    errors = len(result.errors)
    skipped = len(result.skipped)
    executed = result.testsRun - skipped
    all_passed = (
        result.testsRun > 0 and executed > 0 and result.wasSuccessful()
    )
    exit_code = 0 if all_passed else 1

    if result.testsRun > 0 and executed == 0:
        print(
            "ERROR: All discovered regression tests were skipped.",
            file=sys.stderr,
        )

    print(
        f"Summary: executed={result.testsRun}, "
        f"failures={failures}, errors={errors}, "
        f"skipped={skipped}, exit_code={exit_code}"
    )
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
