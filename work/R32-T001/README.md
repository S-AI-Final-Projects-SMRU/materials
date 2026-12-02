# R32-T001 — Regression Tests for `Car` (`python-all-attribute/vehicles.py`)

## Objective and Issue Requirements

- **Task ID**: `R32-T001`
- **Issue**: `#1`
- **Organisation Repository**: `https://github.com/S-AI-Final-Projects-SMRU/materials`
- **Base Branch**: `master`
- **Task Branch**: `R32-T001`
- **Target File**: `python-all-attribute/vehicles.py`
- **Target Class**: `Car`
- **Required Check Runner**: `work/R32-T001/check.py`

The objective is to build a focused, isolated, reproducible `unittest` regression suite and check runner for `Car` in `python-all-attribute/vehicles.py` without introducing unrelated edits, unnecessary dependencies, or unwarranted changes to the production source.

## Existing `Car` Behavior and Source-Line References

Inspection of `python-all-attribute/vehicles.py` (23 lines total) establishes:

- **Line 1**: `__all__ = ["Car", "Truck"]` — `Car` is explicitly exported in the module's `__all__` list.
- **Line 4**: `class Car:` — Defines no custom `__init__`, inheriting `object.__init__(self)` with zero constructor parameters, zero instance attributes (`{}`), and no `stdout` side effects.
- **Lines 5–6**: `def start(self): print("The car is starting")` — Takes no explicit arguments beyond `self`, writes `"The car is starting\n"` to `stdout`, mutates no instance attributes, and implicitly returns `None`.
- **Lines 8–9**: `def drive(self): print("The car is driving")` — Takes no explicit arguments beyond `self`, writes `"The car is driving\n"` to `stdout`, mutates no instance attributes, and implicitly returns `None`.
- **Lines 11–12**: `def stop(self): print("The car is stopping")` — Takes no explicit arguments beyond `self`, writes `"The car is stopping\n"` to `stdout`, mutates no instance attributes, and implicitly returns `None`.
- **Lines 15–23**: `class Truck:` — Sibling exported class (out of scope for `R32-T001`).
- **External dependencies and I/O**: No imports (`sys`, `os`, files, network, randomness, or clock); the only I/O is built-in `print(...)` to `sys.stdout`.

## Fixture Selection and Justification

Because `Car()` and its three public methods (`start()`, `drive()`, `stop()`) accept **no explicit input parameters**, there are no numeric, string, or collection arguments to vary. Instead, the meaningful input domain consists of:

1. **Instantiation** (`Car()`)
2. **Single method invocations** (`start()`, `drive()`, `stop()`)
3. **Ordered and repeated method-call sequences** on a single `Car` instance (`start() -> drive() -> stop()`, and `start() -> start()`), which verify ordering, independence across calls, absence of hidden state transitions, and cumulative `stdout` output.

### Literal Inputs and Independently Specified Expectations

| Fixture | Literal Input | Expected `stdout` | Expected Return(s) | Expected Instance Attributes | Source Precondition |
| --- | --- | --- | --- | --- | --- |
| Smallest valid construction | `Car()` | `""` | Instance of `Car` | `{}` | Line 4 |
| Smallest valid operation | `Car().start()` | `"The car is starting\n"` | `None` | `{}` | Lines 4–6 |
| Single `drive()` | `Car().drive()` | `"The car is driving\n"` | `None` | `{}` | Lines 4, 8–9 |
| Single `stop()` | `Car().stop()` | `"The car is stopping\n"` | `None` | `{}` | Lines 4, 11–12 |
| Ordinary sequence | `car = Car(); car.start(); car.drive(); car.stop()` | `"The car is starting\nThe car is driving\nThe car is stopping\n"` | `(None, None, None)` | `{}` | Lines 4–12 |
| Repeated-operation boundary | `car = Car(); car.start(); car.start()` | `"The car is starting\nThe car is starting\n"` | `(None, None)` | `{}` | Lines 4–6 |
| Public export contract | `vehicles.__all__` and `Car` methods | N/A | `__all__ == ["Car", "Truck"]`, `Car` exported, zero-arg constructor and `(self)` methods | N/A | Lines 1, 4–12 |

All expectations are hardcoded directly in `work/R32-T001/test_car.py` and never derived dynamically from `Car`.

## Regression Coverage (`work/R32-T001/test_car.py`)

`test_car.py` loads only `python-all-attribute/vehicles.py` via `importlib.util.spec_from_file_location` (avoiding accidental imports of sibling modules in `python-all-attribute/`), captures `sys.stdout` with `unittest.mock.patch("sys.stdout", new_callable=io.StringIO)`, never mocks `Car` methods, and implements 9 focused tests in `TestCarRegression`:

1. `test_constructor_and_initial_state` — verifies `Car()` type, empty `car.__dict__ == {}`, and empty `stdout == ""`.
2. `test_start_exact_output` — verifies `Car().start()` emits `"The car is starting\n"`.
3. `test_drive_exact_output` — verifies `Car().drive()` emits `"The car is driving\n"`.
4. `test_stop_exact_output` — verifies `Car().stop()` emits `"The car is stopping\n"`.
5. `test_explicit_return_values` — isolates return-value assertions (`None` for `start()`, `drive()`, and `stop()`).
6. `test_absence_of_instance_mutation` — isolates instance-mutation assertions (`car.__dict__ == {}` initially and after each method call).
7. `test_ordinary_operation_sequence_and_output_order` — verifies `start() -> drive() -> stop()` ordering, `(None, None, None)` returns, and `{}` attributes.
8. `test_repeated_operation_boundary` — verifies calling `start()` twice on one instance prints `"The car is starting\nThe car is starting\n"`, returns `(None, None)`, and leaves `{}` attributes.
9. `test_public_export_contract` — verifies `vehicles.__all__ == ["Car", "Truck"]`, `"Car"` resolves to `vehicles.Car`, `Car()` takes 0 parameters, and `start`, `drive`, `stop` are callable with signature `(self)`.

### Return Values vs. Observable State Mutation

`Car`'s methods operate purely via standard-output side effects (`print(...)`). They return `None` (checked exclusively in `test_explicit_return_values`) and never mutate `self.__dict__` (checked separately in `test_absence_of_instance_mutation`). Keeping these checks separate ensures a failure in either return value or state handling is diagnosed cleanly.

## Testing Framework Decision and Commands

`requirements.txt` specifies only `ruff==0.14.1` and includes no external test runner (`pytest` is not configured or installed). Therefore, Python's standard-library `unittest` framework was selected.

Run the focused regression tests via the required runner from the repository root:

```sh
python3 work/R32-T001/check.py
```

Direct `unittest` invocation from the repository root:

```sh
python3 -m unittest -v work/R32-T001/test_car.py
```

## Baseline, Final Outcomes, and Production Code Status

- **Baseline Commit**: `e95c6b405bee86450df971c3aa04d0f2db221a07`
- **Baseline Run** (`python3 -m unittest -v work/R32-T001/test_car.py`): 9 tests executed, 9 passed, 0 failures, 0 errors, exit code `0`.
- **Final Check Runner** (`python3 work/R32-T001/check.py`): 9 tests executed, 9 passed, 0 failures, 0 errors, exit code `0`.
- **Ruff Verification** (`ruff==0.14.1` in an isolated temporary virtual environment outside the repo): `ruff check work/R32-T001` passed (`All checks passed!`, exit code `0`) and `ruff format --check work/R32-T001` passed (`2 files already formatted`, exit code `0`).
- **Production Code Changes**: **None.** `python-all-attribute/vehicles.py` was left completely unmodified because all baseline regression tests passed against the existing implementation and no observed defect was found within the specified `Car` contract. Passing these tests confirms the tested contract and fixtures only; it does not prove the absence of all possible defects.

## Failure-Propagation Verification

`work/R32-T001/check.py` discovers only `test_*.py` inside `work/R32-T001/`, treats zero discovered or zero executed tests as a failure (exit code `1`), and returns `1` whenever `result.wasSuccessful()` is `False`.

To verify failure propagation without touching tracked production code:

1. An isolated temporary copy of `python-all-attribute/vehicles.py` and `work/R32-T001/` was created in `/tmp/r32_t001_failure_check`.
2. Only the temporary copy's `vehicles.py` was altered (`"The car is starting"` changed to `"The car is idling"`).
3. Running `python3 work/R32-T001/check.py` inside the temporary copy failed 3 tests (`test_start_exact_output`, `test_ordinary_operation_sequence_and_output_order`, `test_repeated_operation_boundary`), reported `executed=9, failures=3, errors=0, skipped=0, exit_code=1`, and exited with status `1`.
4. A second temporary directory with only `check.py` (no `test_*.py`) verified zero-test detection exited with status `1`.
5. Both temporary directories were removed, `git diff` remained empty, and `python3 work/R32-T001/check.py` was re-run in the real repository with exit code `0`.

See `work/R32-T001/evidence.txt` for verbatim command transcripts.

## Limitations

- **Test-scope boundary**: Passing the 9 regression tests in `work/R32-T001/test_car.py` verifies only the documented `Car` public interface, outputs, return values, and lack of instance mutation under the tested fixtures. Passing tests do **not** prove the absence of all possible defects (for example, untested edge cases outside the specified contract).
- **Inherited `dircheck.py` CI conflict**: The repository's inherited `.github/workflows/dircheck.py` (executed by `.github/workflows/linters.yml`) enforces `^[-a-z0-9]{5,}\Z` on every top-level directory and requires a `README.md` directly inside each top-level directory. Because `"work"` is 4 characters long and the assignment requires `work/R32-T001/` (with `README.md` inside `work/R32-T001/`), running `python3 .github/workflows/dircheck.py` exits with code `1` (`work: ensure folder name only uses lowercase letters, numbers, and hyphens` and `work: no README.md found`). This is an inherited upstream repository rule conflicting with the course assignment layout; `.github/workflows/dircheck.py` was intentionally left unmodified.
- **Sibling class out of scope**: `Truck` in `python-all-attribute/vehicles.py` is outside the scope of `R32-T001` (`Target class: Car`).
