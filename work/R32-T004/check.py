"""Verification runner for R32-T004 (queue/src/graph.py City/Queue invariants)."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

MIN_GENERATED_CASES = 100
REQUIRED_DETERMINISTIC_TESTS = frozenset(
    {
        "test_mandatory_fifo_abcd_fixture",
        "test_iteration_consumes_queue",
        "test_deterministic_instance_isolation",
    }
)


class _PropertyTrackingResult(unittest.TextTestResult):
    """Track deterministic vs generated property test execution."""

    def __init__(
        self, stream: object, descriptions: bool, verbosity: int
    ) -> None:
        super().__init__(stream, descriptions, verbosity)
        self.det_attempted = 0
        self.det_passed = 0
        self.det_skipped = 0
        self.det_passed_names: set[str] = set()
        self.prop_attempted = 0
        self.prop_passed = 0
        self.prop_failed = 0
        self.prop_skipped = 0

    @staticmethod
    def _is_prop(test: unittest.TestCase) -> bool:
        return getattr(test, "_testMethodName", "").startswith("test_prop_")

    def startTest(self, test: unittest.TestCase) -> None:
        super().startTest(test)
        if self._is_prop(test):
            self.prop_attempted += 1
        else:
            self.det_attempted += 1

    def addSuccess(self, test: unittest.TestCase) -> None:
        super().addSuccess(test)
        if self._is_prop(test):
            self.prop_passed += 1
        else:
            self.det_passed += 1
            self.det_passed_names.add(getattr(test, "_testMethodName", ""))

    def addFailure(self, test: unittest.TestCase, err: object) -> None:
        super().addFailure(test, err)
        if self._is_prop(test):
            self.prop_failed += 1

    def addError(self, test: unittest.TestCase, err: object) -> None:
        super().addError(test, err)
        if self._is_prop(test):
            self.prop_failed += 1

    def addSkip(self, test: unittest.TestCase, reason: str) -> None:
        super().addSkip(test, reason)
        if self._is_prop(test):
            self.prop_skipped += 1
        else:
            self.det_skipped += 1

    @property
    def prop_completed(self) -> int:
        return self.prop_attempted - self.prop_skipped


def main() -> int:
    """Discover and execute the repository-native City/Queue tests."""
    repo_root = Path(__file__).resolve().parents[2]
    target_dir = repo_root / "queue" / "src"
    test_file = target_dir / "test_graph.py"

    if not test_file.is_file():
        print(
            f"ERROR: Missing repository-native test file: {test_file}",
            file=sys.stderr,
        )
        return 1

    loader = unittest.TestLoader()
    suite = loader.discover(
        start_dir=str(target_dir),
        pattern="test_graph.py",
        top_level_dir=str(target_dir),
    )

    if suite.countTestCases() == 0:
        print(
            "ERROR: Zero tests discovered in test_graph.py.", file=sys.stderr
        )
        return 1

    if str(target_dir) not in sys.path:
        sys.path.insert(0, str(target_dir))
    import test_graph

    available_generated = sum(
        1
        for name in dir(test_graph.TestCityQueueProperties)
        if name.startswith("test_prop_")
    )

    runner = unittest.TextTestRunner(
        verbosity=1, resultclass=_PropertyTrackingResult
    )
    result = runner.run(suite)
    assert isinstance(result, _PropertyTrackingResult)

    if result.testsRun == 0:
        print("ERROR: Zero tests were executed.", file=sys.stderr)
        return 1

    if len(result.skipped) == result.testsRun:
        print("ERROR: All executed tests were skipped.", file=sys.stderr)
        return 1

    if not result.wasSuccessful():
        return 1

    missing_det = REQUIRED_DETERMINISTIC_TESTS - result.det_passed_names
    if result.det_skipped > 0 or missing_det:
        print(
            f"ERROR: Required deterministic tests not executed/passed: "
            f"skipped={result.det_skipped}, missing={sorted(missing_det)}.",
            file=sys.stderr,
        )
        return 1

    if result.prop_skipped > 0 or result.prop_passed < MIN_GENERATED_CASES:
        print(
            f"ERROR: Insufficient generated property coverage: "
            f"available={available_generated}, attempted={result.prop_attempted}, "
            f"completed={result.prop_completed}, passed={result.prop_passed}, "
            f"failed={result.prop_failed}, skipped={result.prop_skipped}.",
            file=sys.stderr,
        )
        return 1

    print(
        f"PASS: Executed {result.testsRun} unittest method(s) "
        f"[deterministic={result.det_passed}/{result.det_attempted}, "
        f"generated: available={available_generated}, attempted={result.prop_attempted}, "
        f"completed={result.prop_completed}, passed={result.prop_passed}, "
        f"failed={result.prop_failed}, skipped={result.prop_skipped}]."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
