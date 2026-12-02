"""Focused regression check runner for task R32-T001.

Executes only the unittest regression suite in work/R32-T001 and
propagates test failures, errors, or zero discovered tests via a
nonzero exit code.
"""

from pathlib import Path
import sys
import unittest

TASK_DIR = Path(__file__).resolve().parent


def main() -> int:
    """Discover and execute focused R32-T001 regression tests."""
    loader = unittest.TestLoader()
    suite = loader.discover(
        start_dir=str(TASK_DIR),
        pattern="test_*.py",
        top_level_dir=str(TASK_DIR),
    )

    discovered = suite.countTestCases()
    if discovered == 0:
        print(
            f"ERROR: Zero regression tests discovered in {TASK_DIR}.",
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
