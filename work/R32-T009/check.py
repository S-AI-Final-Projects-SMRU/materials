"""Verification runner and scaling experiment for R32-T009 (numpy-tutorial)."""

from __future__ import annotations

import random
import statistics
import sys
import time
import unittest
from pathlib import Path

REQUIRED_TESTS = frozenset(
    {
        "test_explicit_int64_fixtures",
        "test_generated_int64_against_builtin_sum",
        "test_readme_documented_example",
    }
)
REQUIRED_SIZES = (10_000, 100_000, 1_000_000)
REQUIRED_REPETITIONS = 5
SIZES = (10_000, 100_000, 1_000_000)
REPETITIONS = 5
SEED = 32009


class _TrackingResult(unittest.TextTestResult):
    """Track passed and skipped test method names."""

    def __init__(
        self, stream: object, descriptions: bool, verbosity: int
    ) -> None:
        super().__init__(stream, descriptions, verbosity)
        self.passed_names: set[str] = set()
        self.skipped_names: set[str] = set()

    def addSuccess(self, test: unittest.TestCase) -> None:
        super().addSuccess(test)
        self.passed_names.add(getattr(test, "_testMethodName", ""))

    def addSkip(self, test: unittest.TestCase, reason: str) -> None:
        super().addSkip(test, reason)
        self.skipped_names.add(getattr(test, "_testMethodName", ""))


def run_scaling_experiment() -> list[dict[str, int]]:
    """Run 5 repetitions per size (10k, 100k, 1M) timing only np.sum(arr)."""
    import numpy as np

    # Warmup outside timed interval
    _ = np.sum(np.array([1, 2, 3], dtype=np.int64))

    rng = random.Random(SEED)
    records: list[dict[str, int]] = []

    for size in SIZES:
        for rep in range(1, REPETITIONS + 1):
            py_values = [rng.randint(-100, 100) for _ in range(size)]
            expected = sum(py_values)
            arr = np.array(py_values, dtype=np.int64)
            snapshot = arr.copy()

            t0 = time.perf_counter_ns()
            actual = np.sum(arr)
            t1 = time.perf_counter_ns()

            if int(actual) != expected:
                raise AssertionError(
                    f"size={size} rep={rep}: expected={expected} actual={int(actual)}"
                )
            if not isinstance(actual, np.int64):
                raise AssertionError(
                    f"size={size} rep={rep}: unexpected dtype {type(actual)}"
                )
            if not np.array_equal(arr, snapshot):
                raise AssertionError(
                    f"size={size} rep={rep}: input array mutated"
                )

            records.append(
                {
                    "size": size,
                    "seed": SEED,
                    "rep": rep,
                    "expected": expected,
                    "actual": int(actual),
                    "elapsed_ns": t1 - t0,
                }
            )
    return records


def main() -> int:
    """Run focused correctness tests and the scaling experiment."""
    try:
        import numpy as np  # noqa: F401
    except ImportError as exc:
        print(
            f"ERROR: Missing required dependency 'numpy' ({exc}).\n"
            "Install pinned dependencies in your virtual environment:\n"
            "  python3 -m venv $HOME/.venvs/r32_t009\n"
            "  source $HOME/.venvs/r32_t009/bin/activate\n"
            "  python3 -m pip install -r work/R32-T009/requirements.txt",
            file=sys.stderr,
        )
        return 1

    repo_root = Path(__file__).resolve().parents[2]
    target_dir = repo_root / "numpy-tutorial"
    test_file = target_dir / "test_complexity.py"

    if not test_file.is_file():
        print(
            f"ERROR: Missing repository-native test file: {test_file}",
            file=sys.stderr,
        )
        return 1

    loader = unittest.TestLoader()
    suite = loader.discover(
        start_dir=str(target_dir),
        pattern="test_complexity.py",
        top_level_dir=str(target_dir),
    )

    if suite.countTestCases() == 0:
        print(
            "ERROR: Zero tests discovered in test_complexity.py.",
            file=sys.stderr,
        )
        return 1

    runner = unittest.TextTestRunner(verbosity=2, resultclass=_TrackingResult)
    result = runner.run(suite)
    assert isinstance(result, _TrackingResult)

    if (
        result.testsRun == 0
        or len(result.skipped) == result.testsRun
        or not result.wasSuccessful()
    ):
        return 1

    missing_required = REQUIRED_TESTS - result.passed_names
    skipped_required = REQUIRED_TESTS & result.skipped_names
    if missing_required or skipped_required:
        print(
            f"ERROR: Required tests not executed/passed: "
            f"missing={sorted(missing_required)}, skipped={sorted(skipped_required)}.",
            file=sys.stderr,
        )
        return 1

    records = run_scaling_experiment()
    if len(records) != len(REQUIRED_SIZES) * REQUIRED_REPETITIONS:
        print(
            f"ERROR: Expected {len(REQUIRED_SIZES) * REQUIRED_REPETITIONS} measurements, "
            f"got {len(records)}.",
            file=sys.stderr,
        )
        return 1

    for r in records:
        print(
            f"MEASUREMENT size={r['size']} seed={r['seed']} rep={r['rep']} "
            f"expected={r['expected']} actual={r['actual']} elapsed_ns={r['elapsed_ns']}"
        )

    for size in REQUIRED_SIZES:
        size_recs = [r for r in records if r["size"] == size]
        unique_reps = {r["rep"] for r in size_recs}
        if len(size_recs) != REQUIRED_REPETITIONS or unique_reps != set(
            range(1, REQUIRED_REPETITIONS + 1)
        ):
            print(
                f"ERROR: Expected {REQUIRED_REPETITIONS} unique repetitions for size={size}, "
                f"got {sorted(unique_reps)}.",
                file=sys.stderr,
            )
            return 1
        times = [r["elapsed_ns"] for r in size_recs]
        print(
            f"BENCH size={size} reps={len(size_recs)} "
            f"median_ns={int(statistics.median(times))} min_ns={min(times)} max_ns={max(times)}"
        )

    print(
        f"PASS: Executed {result.testsRun} unittest method(s) "
        f"(passed={len(result.passed_names)}, skipped={len(result.skipped_names)}) "
        f"and {len(records)} scaling measurement(s)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
