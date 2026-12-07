"""Focused regression tests for Car in python-all-attribute/vehicles.py.

Task: R32-T001 (Issue #1)
Target source: python-all-attribute/vehicles.py
Target class: Car
"""

import importlib.util
import inspect
import io
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

VEHICLES_PATH = Path(__file__).resolve().parent / "vehicles.py"


def load_vehicles_module():
    """Load only python-all-attribute/vehicles.py by explicit file path."""
    if not VEHICLES_PATH.is_file():
        raise FileNotFoundError(f"Expected target module at {VEHICLES_PATH}")
    spec = importlib.util.spec_from_file_location(
        "r32_t001_target_vehicles",
        VEHICLES_PATH,
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"Unable to build module spec for {VEHICLES_PATH}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


vehicles = load_vehicles_module()
Car = vehicles.Car


class TestCarRegression(unittest.TestCase):
    """Regression suite for the public contract and behavior of Car."""

    def test_constructor_and_initial_state(self):
        """Verify Car() creates an instance with {} attrs and no stdout.

        Source preconditions (python-all-attribute/vehicles.py):
        - Line 4: `class Car:` defines no custom `__init__`, inheriting
          `object.__init__(self)` with zero parameters and no stdout output.
        - Lines 5-9: Class docstring states `Car()` takes no arguments.
        Fixture (smallest valid construction):
        - Input: Car()
        - Expected attributes: {}
        - Expected stdout: ""
        """
        expected_attrs = {}
        expected_stdout = ""

        with patch("sys.stdout", new_callable=io.StringIO) as buf:
            car = Car()

        actual_attrs = dict(car.__dict__)
        actual_stdout = buf.getvalue()

        self.assertIsInstance(
            car,
            Car,
            msg=(
                "Input: Car() | Expected type: Car | "
                f"Actual type: {type(car)!r}"
            ),
        )
        self.assertEqual(
            actual_attrs,
            expected_attrs,
            msg=(
                "Input: Car() | Expected attrs: "
                f"{expected_attrs!r} | Actual attrs: {actual_attrs!r}"
            ),
        )
        self.assertEqual(
            actual_stdout,
            expected_stdout,
            msg=(
                "Input: Car() | Expected stdout: "
                f"{expected_stdout!r} | Actual stdout: {actual_stdout!r}"
            ),
        )

    def test_start_exact_output(self):
        """Verify Car().start() prints the exact expected starting line.

        Source preconditions (python-all-attribute/vehicles.py):
        - Line 4: `class Car:` accepts zero constructor arguments.
        - Lines 11-12: `def start(self): print("The car is starting")`.
        Fixture (smallest valid operation):
        - Input: Car().start()
        - Expected stdout: "The car is starting\\n"
        """
        expected_stdout = "The car is starting\n"

        with patch("sys.stdout", new_callable=io.StringIO) as buf:
            Car().start()

        actual_stdout = buf.getvalue()
        self.assertEqual(
            actual_stdout,
            expected_stdout,
            msg=(
                "Input: Car().start() | Expected stdout: "
                f"{expected_stdout!r} | Actual stdout: {actual_stdout!r}"
            ),
        )

    def test_drive_exact_output(self):
        """Verify Car().drive() prints the exact expected driving line.

        Source preconditions (python-all-attribute/vehicles.py):
        - Line 4: `class Car:` accepts zero constructor arguments.
        - Lines 14-15: `def drive(self): print("The car is driving")`.
        Fixture:
        - Input: Car().drive()
        - Expected stdout: "The car is driving\\n"
        """
        expected_stdout = "The car is driving\n"

        with patch("sys.stdout", new_callable=io.StringIO) as buf:
            Car().drive()

        actual_stdout = buf.getvalue()
        self.assertEqual(
            actual_stdout,
            expected_stdout,
            msg=(
                "Input: Car().drive() | Expected stdout: "
                f"{expected_stdout!r} | Actual stdout: {actual_stdout!r}"
            ),
        )

    def test_stop_exact_output(self):
        """Verify Car().stop() prints the exact expected stopping line.

        Source preconditions (python-all-attribute/vehicles.py):
        - Line 4: `class Car:` accepts zero constructor arguments.
        - Lines 17-18: `def stop(self): print("The car is stopping")`.
        Fixture:
        - Input: Car().stop()
        - Expected stdout: "The car is stopping\\n"
        """
        expected_stdout = "The car is stopping\n"

        with patch("sys.stdout", new_callable=io.StringIO) as buf:
            Car().stop()

        actual_stdout = buf.getvalue()
        self.assertEqual(
            actual_stdout,
            expected_stdout,
            msg=(
                "Input: Car().stop() | Expected stdout: "
                f"{expected_stdout!r} | Actual stdout: {actual_stdout!r}"
            ),
        )

    def test_explicit_return_values(self):
        """Verify start(), drive(), and stop() each return None.

        Source preconditions (python-all-attribute/vehicles.py):
        - Lines 11-12: `start(self)` has no `return` statement -> returns None.
        - Lines 14-15: `drive(self)` has no `return` statement -> returns None.
        - Lines 17-18: `stop(self)` has no `return` statement -> returns None.
        Fixture:
        - Input: car.start(), car.drive(), car.stop()
        - Expected return values: (None, None, None)
        """
        car = Car()
        expected_returns = (None, None, None)

        with patch("sys.stdout", new_callable=io.StringIO):
            start_ret = car.start()
            drive_ret = car.drive()
            stop_ret = car.stop()

        actual_returns = (start_ret, drive_ret, stop_ret)
        self.assertIsNone(
            start_ret,
            msg=(
                "Input: car.start() | Expected return: None | "
                f"Actual return: {start_ret!r}"
            ),
        )
        self.assertIsNone(
            drive_ret,
            msg=(
                "Input: car.drive() | Expected return: None | "
                f"Actual return: {drive_ret!r}"
            ),
        )
        self.assertIsNone(
            stop_ret,
            msg=(
                "Input: car.stop() | Expected return: None | "
                f"Actual return: {stop_ret!r}"
            ),
        )
        self.assertEqual(
            actual_returns,
            expected_returns,
            msg=(
                "Input: [car.start(), car.drive(), car.stop()] | "
                f"Expected returns: {expected_returns!r} | "
                f"Actual returns: {actual_returns!r}"
            ),
        )

    def test_absence_of_instance_mutation(self):
        """Verify calling Car methods does not mutate instance attributes.

        Source preconditions (python-all-attribute/vehicles.py):
        - Lines 4-18: Neither `Car` nor `start`, `drive`, `stop` assigns any
          attributes on `self`.
        Fixture:
        - Input: car = Car(); car.start(); car.drive(); car.stop()
        - Expected attributes after each call: {}
        """
        car = Car()
        expected_attrs = {}

        self.assertEqual(
            dict(car.__dict__),
            expected_attrs,
            msg=(
                "Input: Car() | Expected attrs: {} | "
                f"Actual attrs: {dict(car.__dict__)!r}"
            ),
        )

        with patch("sys.stdout", new_callable=io.StringIO):
            for method_name in ("start", "drive", "stop"):
                getattr(car, method_name)()
                actual_attrs = dict(car.__dict__)
                self.assertEqual(
                    actual_attrs,
                    expected_attrs,
                    msg=(
                        f"Input: car.{method_name}() | "
                        f"Expected attrs: {expected_attrs!r} | "
                        f"Actual attrs: {actual_attrs!r}"
                    ),
                )

    def test_ordinary_operation_sequence_and_output_order(self):
        """Verify start -> drive -> stop sequence output, returns, and state.

        Source preconditions (python-all-attribute/vehicles.py):
        - Lines 4-18: `Car` provides `start()`, `drive()`, and `stop()`,
          each printing one line and returning None without mutating `self`.
        Fixture (ordinary input):
        - Input: One Car instance; call start(), drive(), stop() in order
        - Expected stdout:
          "The car is starting\\nThe car is driving\\nThe car is stopping\\n"
        - Expected return values: (None, None, None)
        - Expected attributes: {}
        """
        car = Car()
        expected_stdout = (
            "The car is starting\nThe car is driving\nThe car is stopping\n"
        )
        expected_returns = (None, None, None)
        expected_attrs = {}

        with patch("sys.stdout", new_callable=io.StringIO) as buf:
            returns = (car.start(), car.drive(), car.stop())

        actual_stdout = buf.getvalue()
        actual_attrs = dict(car.__dict__)

        self.assertEqual(
            actual_stdout,
            expected_stdout,
            msg=(
                "Input: car.start(); car.drive(); car.stop() | "
                f"Expected stdout: {expected_stdout!r} | "
                f"Actual stdout: {actual_stdout!r}"
            ),
        )
        self.assertEqual(
            returns,
            expected_returns,
            msg=(
                "Input: car.start(); car.drive(); car.stop() | "
                f"Expected returns: {expected_returns!r} | "
                f"Actual returns: {returns!r}"
            ),
        )
        self.assertEqual(
            actual_attrs,
            expected_attrs,
            msg=(
                "Input: car.start(); car.drive(); car.stop() | "
                f"Expected attrs: {expected_attrs!r} | "
                f"Actual attrs: {actual_attrs!r}"
            ),
        )

    def test_repeated_operation_boundary(self):
        """Verify calling start() twice repeats output without state change.

        Source preconditions (python-all-attribute/vehicles.py):
        - Lines 11-12: `start(self)` unconditionally prints
          "The car is starting" and does not track started state.
        Fixture (repeated-operation boundary):
        - Input: One Car instance; call start() twice
        - Expected stdout: "The car is starting\\nThe car is starting\\n"
        - Expected return values: (None, None)
        - Expected attributes: {}
        """
        car = Car()
        expected_stdout = "The car is starting\nThe car is starting\n"
        expected_returns = (None, None)
        expected_attrs = {}

        with patch("sys.stdout", new_callable=io.StringIO) as buf:
            returns = (car.start(), car.start())

        actual_stdout = buf.getvalue()
        actual_attrs = dict(car.__dict__)

        self.assertEqual(
            actual_stdout,
            expected_stdout,
            msg=(
                "Input: car.start(); car.start() | "
                f"Expected stdout: {expected_stdout!r} | "
                f"Actual stdout: {actual_stdout!r}"
            ),
        )
        self.assertEqual(
            returns,
            expected_returns,
            msg=(
                "Input: car.start(); car.start() | "
                f"Expected returns: {expected_returns!r} | "
                f"Actual returns: {returns!r}"
            ),
        )
        self.assertEqual(
            actual_attrs,
            expected_attrs,
            msg=(
                "Input: car.start(); car.start() | "
                f"Expected attrs: {expected_attrs!r} | "
                f"Actual attrs: {actual_attrs!r}"
            ),
        )

    def test_public_export_contract(self):
        """Verify Car is exported via __all__ and exposes expected methods.

        Source preconditions (python-all-attribute/vehicles.py):
        - Line 1: `__all__ = ["Car", "Truck"]`
        - Lines 4-18: `Car` defines `start(self)`, `drive(self)`, `stop(self)`.
        Fixture:
        - Input: vehicles.__all__
        - Expected exports: ["Car", "Truck"] with Car resolving to vehicles.Car
        """
        expected_all = ["Car", "Truck"]
        actual_all = getattr(vehicles, "__all__", None)

        self.assertEqual(
            actual_all,
            expected_all,
            msg=(
                "Input: vehicles.__all__ | "
                f"Expected: {expected_all!r} | Actual: {actual_all!r}"
            ),
        )
        self.assertIn(
            "Car",
            actual_all,
            msg=(
                "Input: 'Car' in vehicles.__all__ | "
                f"Actual __all__: {actual_all!r}"
            ),
        )
        exported_namespace = {
            name: getattr(vehicles, name) for name in actual_all
        }
        exported_car = exported_namespace.get("Car")
        self.assertIs(
            exported_car,
            Car,
            msg=(
                "Input: wildcard export lookup for 'Car' | "
                f"Expected: {Car!r} | Actual: {exported_car!r}"
            ),
        )
        self.assertEqual(
            list(inspect.signature(Car).parameters),
            [],
            msg=(
                "Input: inspect.signature(Car).parameters | "
                "Expected: [] | "
                f"Actual: {list(inspect.signature(Car).parameters)!r}"
            ),
        )
        for method_name in ("start", "drive", "stop"):
            method = getattr(Car, method_name, None)
            self.assertTrue(
                callable(method),
                msg=(
                    f"Input: getattr(Car, {method_name!r}) | "
                    "Expected: callable method"
                ),
            )
            params = list(inspect.signature(method).parameters)
            self.assertEqual(
                params,
                ["self"],
                msg=(
                    f"Input: inspect.signature(Car.{method_name}) | "
                    f"Expected params: ['self'] | Actual params: {params!r}"
                ),
            )


if __name__ == "__main__":
    unittest.main()
