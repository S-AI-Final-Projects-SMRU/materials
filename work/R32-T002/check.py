"""Focused boundary-case check runner for task R32-T002.

Executes only positron-ide/src/test_analyze_sales.py using unittest and
propagates assertion failures, errors, missing/zero discovered tests,
or all-skipped execution via a nonzero exit code.
"""

from pathlib import Path
import sys
import unittest

REPO_ROOT = Path(__file__).resolve().parents[2]
TEST_DIR = REPO_ROOT / "positron-ide" / "src"
TEST_FILE = TEST_DIR / "test_analyze_sales.py"


def main() -> int:
    """Discover and execute focused R32-T002 boundary regression tests."""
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

    run_count = result.testsRun
    failures = len(result.failures)
    errors = len(result.errors)
    skipped = len(result.skipped)
    executed = run_count - skipped
    passed = max(0, executed - failures - errors)
    all_passed = run_count > 0 and executed > 0 and result.wasSuccessful()
    exit_code = 0 if all_passed else 1

    if run_count > 0 and executed == 0:
        print(
            "ERROR: All discovered regression tests were skipped.",
            file=sys.stderr,
        )

    print(
        f"Summary: discovered={discovered}, run={run_count}, "
        f"passed={passed}, failed={failures}, errors={errors}, "
        f"skipped={skipped}, exit_code={exit_code}"
    )
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
