"""Deterministic and property-based FIFO/isolation tests for graph.Queue with City."""

from __future__ import annotations

import random
import sys
import unittest
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from graph import City, Queue  # noqa: E402

SEED = 32004
NUM_GENERATED_CASES = 128

CITY_POOL: tuple[City, ...] = (
    City("London", "UK", 2024, 51.5072, -0.1276),
    City("Paris", "France", 2024, 48.8566, 2.3522),
    City("Tokyo", "Japan", 2024, 35.6762, 139.6503),
    City("Cairo", "Egypt", None, 30.0444, 31.2357),
    City("Lima", "Peru", 2020, -12.0464, -77.0428),
    City("Sydney", "Australia", 2022, -33.8688, 151.2093),
)


class TestCityQueueDeterministic(unittest.TestCase):
    """Deterministic FIFO, empty-state, iteration, and isolation fixtures."""

    def test_mandatory_fifo_abcd_fixture(self) -> None:
        """Verify the exact 9-step A/B/C/D FIFO table, empty-state, and reuse."""
        city_a = City("Aberdeen", "UK", 2021, 57.1497, -2.0943)
        city_b = City("Bristol", "UK", 2022, 51.4545, -2.5879)
        city_c = City("Cardiff", "UK", 2023, 51.4816, -3.1791)
        city_d = City("Dundee", "UK", 2024, 56.4620, -2.9707)

        queue = Queue()
        self.assertFalse(bool(queue))
        self.assertEqual(len(queue), 0)
        with self.assertRaises(IndexError):
            queue.dequeue()

        removed: list[City] = []

        self.assertIsNone(queue.enqueue(city_a))
        self.assertTrue(bool(queue))
        self.assertEqual(len(queue), 1)

        self.assertIsNone(queue.enqueue(city_b))
        self.assertEqual(len(queue), 2)

        self.assertIsNone(queue.enqueue(city_c))
        self.assertEqual(len(queue), 3)

        removed.append(queue.dequeue())
        self.assertEqual(removed[-1], city_a)
        self.assertEqual(len(queue), 2)

        removed.append(queue.dequeue())
        self.assertEqual(removed[-1], city_b)
        self.assertEqual(len(queue), 1)

        self.assertIsNone(queue.enqueue(city_d))
        self.assertEqual(len(queue), 2)

        removed.append(queue.dequeue())
        self.assertEqual(removed[-1], city_c)
        self.assertEqual(len(queue), 1)

        removed.append(queue.dequeue())
        self.assertEqual(removed[-1], city_d)
        self.assertEqual(len(queue), 0)

        self.assertEqual(removed, [city_a, city_b, city_c, city_d])
        self.assertFalse(bool(queue))
        with self.assertRaises(IndexError):
            queue.dequeue()

        # Reuse after draining
        self.assertIsNone(queue.enqueue(city_a))
        self.assertEqual(len(queue), 1)
        self.assertEqual(queue.dequeue(), city_a)
        self.assertEqual(len(queue), 0)

    def test_iteration_consumes_queue(self) -> None:
        """Verify IterableMixin.__iter__ drains the queue destructively."""
        city_a = CITY_POOL[0]
        city_b = CITY_POOL[1]
        queue = Queue(city_a, city_b)
        self.assertEqual(len(queue), 2)
        items = list(queue)
        self.assertEqual(items, [city_a, city_b])
        self.assertEqual(len(queue), 0)
        self.assertFalse(bool(queue))

    def test_deterministic_instance_isolation(self) -> None:
        """Verify two independent Queue instances do not share state."""
        q1 = Queue()
        q2 = Queue()
        c1, c2, c3 = CITY_POOL[0], CITY_POOL[1], CITY_POOL[2]

        q1.enqueue(c1)
        q2.enqueue(c2)
        q1.enqueue(c3)

        self.assertEqual(len(q1), 2)
        self.assertEqual(len(q2), 1)
        self.assertEqual(q2.dequeue(), c2)
        self.assertEqual(len(q2), 0)
        self.assertEqual(len(q1), 2)
        self.assertEqual(q1.dequeue(), c1)
        self.assertEqual(q1.dequeue(), c3)
        self.assertEqual(len(q1), 0)


class TestCityQueueProperties(unittest.TestCase):
    """Generated property tests comparing Queue against an independent list model."""


def _run_single_queue_case(case_id: int, rng: random.Random) -> None:
    queue = Queue()
    model: list[City] = []
    num_ops = rng.randint(10, 40)

    for op_idx in range(num_ops):
        do_dequeue = bool(model) and rng.random() < 0.45
        if do_dequeue:
            expected = model.pop(0)
            actual = queue.dequeue()
            if actual != expected:
                raise AssertionError(
                    f"seed={SEED} case={case_id} op={op_idx} dequeue: "
                    f"expected={expected!r} actual={actual!r}"
                )
        else:
            city = rng.choice(CITY_POOL)
            model.append(city)
            ret = queue.enqueue(city)
            if ret is not None:
                raise AssertionError(
                    f"seed={SEED} case={case_id} op={op_idx} enqueue({city!r}): "
                    f"expected=None actual={ret!r}"
                )
        if len(queue) != len(model):
            raise AssertionError(
                f"seed={SEED} case={case_id} op={op_idx} len: "
                f"expected={len(model)} actual={len(queue)}"
            )
        if bool(queue) != bool(model):
            raise AssertionError(
                f"seed={SEED} case={case_id} op={op_idx} bool: "
                f"expected={bool(model)} actual={bool(queue)}"
            )

    while model:
        expected = model.pop(0)
        actual = queue.dequeue()
        if actual != expected:
            raise AssertionError(
                f"seed={SEED} case={case_id} drain: expected={expected!r} actual={actual!r}"
            )
        if len(queue) != len(model) or bool(queue) != bool(model):
            raise AssertionError(
                f"seed={SEED} case={case_id} drain-state: "
                f"expected=({len(model)}, {bool(model)}) actual=({len(queue)}, {bool(queue)})"
            )
    if len(queue) != 0 or bool(queue):
        raise AssertionError(
            f"seed={SEED} case={case_id} post-drain: expected len=0 actual={len(queue)}"
        )


def _run_isolation_case(case_id: int, rng: random.Random) -> None:
    q1, q2 = Queue(), Queue()
    m1: list[City] = []
    m2: list[City] = []
    num_ops = rng.randint(10, 40)

    for op_idx in range(num_ops):
        target = rng.choice((1, 2))
        q, m = (q1, m1) if target == 1 else (q2, m2)
        if m and rng.random() < 0.45:
            expected = m.pop(0)
            actual = q.dequeue()
            if actual != expected:
                raise AssertionError(
                    f"seed={SEED} case={case_id} op={op_idx} q{target}.dequeue: "
                    f"expected={expected!r} actual={actual!r}"
                )
        else:
            city = rng.choice(CITY_POOL)
            m.append(city)
            ret = q.enqueue(city)
            if ret is not None:
                raise AssertionError(
                    f"seed={SEED} case={case_id} op={op_idx} q{target}.enqueue: "
                    f"expected=None actual={ret!r}"
                )
        if (
            len(q1) != len(m1)
            or bool(q1) != bool(m1)
            or len(q2) != len(m2)
            or bool(q2) != bool(m2)
        ):
            raise AssertionError(
                f"seed={SEED} case={case_id} op={op_idx} state: "
                f"expected=(({len(m1)}, {bool(m1)}), ({len(m2)}, {bool(m2)})) "
                f"actual=(({len(q1)}, {bool(q1)}), ({len(q2)}, {bool(q2)}))"
            )

    for label, q, m in (("q1", q1, m1), ("q2", q2, m2)):
        while m:
            expected = m.pop(0)
            actual = q.dequeue()
            if actual != expected:
                raise AssertionError(
                    f"seed={SEED} case={case_id} {label}.drain: "
                    f"expected={expected!r} actual={actual!r}"
                )
            if len(q) != len(m) or bool(q) != bool(m):
                raise AssertionError(
                    f"seed={SEED} case={case_id} {label}.drain-state: "
                    f"expected=({len(m)}, {bool(m)}) actual=({len(q)}, {bool(q)})"
                )


def _make_property_test(case_id: int):
    def _test(self: TestCityQueueProperties) -> None:
        rng = random.Random(SEED + case_id)
        if case_id % 2 == 1:
            _run_single_queue_case(case_id, rng)
        else:
            _run_isolation_case(case_id, rng)

    _test.__doc__ = (
        f"Generated FIFO/isolation property case {case_id:03d} (seed={SEED})."
    )
    return _test


for _case_id in range(1, NUM_GENERATED_CASES + 1):
    setattr(
        TestCityQueueProperties,
        f"test_prop_{_case_id:03d}",
        _make_property_test(_case_id),
    )


if __name__ == "__main__":
    unittest.main()
