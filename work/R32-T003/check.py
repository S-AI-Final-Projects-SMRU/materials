"""Verification runner for R32-T003 (basic-input-output-in-python/greeter.py)."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

MIN_REFERENCE_COMPARISONS = 22


class _ReferenceTrackingResult(unittest.TextTestResult):
    """Track attempted, completed, passed, and skipped reference test cases."""

    def __init__(
        self, stream: object, descriptions: bool, verbosity: int
    ) -> None:
        super().__init__(stream, descriptions, verbosity)
        self.ref_attempted = 0
        self.ref_passed = 0
        self.ref_skipped = 0

    @staticmethod
    def _is_reference_test(test: unittest.TestCase) -> bool:
        method_name = getattr(test, "_testMethodName", "")
        return method_name.startswith("test_ref_")

    def startTest(self, test: unittest.TestCase) -> None:
        super().startTest(test)
        if self._is_reference_test(test):
            self.ref_attempted += 1

    def addSuccess(self, test: unittest.TestCase) -> None:
        super().addSuccess(test)
        if self._is_reference_test(test):
            self.ref_passed += 1

    def addSkip(self, test: unittest.TestCase, reason: str) -> None:
        super().addSkip(test, reason)
        if self._is_reference_test(test):
            self.ref_skipped += 1

    @property
    def ref_completed(self) -> int:
        return self.ref_attempted - self.ref_skipped


def main() -> int:
    """Discover and execute the repository-native greeter tests."""
    repo_root = Path(__file__).resolve().parents[2]
    target_dir = repo_root / "basic-input-output-in-python"
    test_file = target_dir / "test_greeter.py"

    if not test_file.is_file():
        print(
            f"ERROR: Missing repository-native test file: {test_file}",
            file=sys.stderr,
        )
        return 1

    loader = unittest.TestLoader()
    suite = loader.discover(
        start_dir=str(target_dir),
        pattern="test_greeter.py",
        top_level_dir=str(target_dir),
    )

    test_count = suite.countTestCases()
    if test_count == 0:
        print(
            "ERROR: Zero tests discovered in test_greeter.py.", file=sys.stderr
        )
        return 1

    if str(target_dir) not in sys.path:
        sys.path.insert(0, str(target_dir))
    import test_greeter

    available_fixtures = len(getattr(test_greeter, "REFERENCE_CASES", ()))
    if available_fixtures < MIN_REFERENCE_COMPARISONS:
        print(
            f"ERROR: Expected at least {MIN_REFERENCE_COMPARISONS} available reference "
            f"fixtures, found {available_fixtures}.",
            file=sys.stderr,
        )
        return 1

    runner = unittest.TextTestRunner(
        verbosity=2, resultclass=_ReferenceTrackingResult
    )
    result = runner.run(suite)
    assert isinstance(result, _ReferenceTrackingResult)

    if result.testsRun == 0:
        print("ERROR: Zero tests were executed.", file=sys.stderr)
        return 1

    if len(result.skipped) == result.testsRun:
        print("ERROR: All executed tests were skipped.", file=sys.stderr)
        return 1

    if not result.wasSuccessful():
        return 1

    if result.ref_skipped > 0 or result.ref_passed < MIN_REFERENCE_COMPARISONS:
        print(
            f"ERROR: Insufficient executed reference coverage: "
            f"available={available_fixtures}, attempted={result.ref_attempted}, "
            f"completed={result.ref_completed}, passed={result.ref_passed}, "
            f"skipped={result.ref_skipped}.",
            file=sys.stderr,
        )
        return 1

    print(
        f"PASS: Executed {result.testsRun} unittest method(s) "
        f"(available_fixtures={available_fixtures}, ref_attempted={result.ref_attempted}, "
        f"ref_completed={result.ref_completed}, ref_passed={result.ref_passed}, "
        f"ref_skipped={result.ref_skipped})."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
