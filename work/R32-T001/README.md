# R32-T001 — Regression Tests and Contract Documentation for `Car` (`python-all-attribute/vehicles.py`)

## Objective and Issue Requirements

- **Task ID**: `R32-T001`
- **Issue**: `#1`
- **Existing Pull Request**: `#11`
- **Organisation Repository**: `https://github.com/S-AI-Final-Projects-SMRU/materials`
- **Personal Fork**: `https://github.com/Jabeer0018/materials`
- **Base Branch**: `master`
- **Task Branch**: `R32-T001`
- **Target File**: `python-all-attribute/vehicles.py`
- **Target Class**: `Car`
- **Relocated Regression Suite**: `python-all-attribute/test_vehicles.py`
- **Required Check Runner**: `work/R32-T001/check.py`

> **Note on `work/` Scope**: `work/R32-T001/` contains course-specific verification evidence and the check runner required by the academic project workflow. It is retained for the current course PR (`#11`) and **must not** be included in any future PR to the original upstream `realpython/materials` repository.

## Instructor Review Feedback and Corrections Applied

Following review of PR `#11` (commit `77dcf08f`), the instructor confirmed the nine regression tests and check runner were strong and requested two code changes plus corresponding updates to the runner and evidence:

1. **Correction A — Document `Car`'s input/output contract (`python-all-attribute/vehicles.py`)**:
   - Added a concise class-level docstring to `Car` (lines 5–9) stating that `Car()` takes no arguments, and that `start()`, `drive()`, and `stop()` each print one fixed line, return `None`, and do not modify the instance.
   - Preserved all signatures, `print(...)` calls, `Truck`, and `__all__` with zero functional behaviour changes.
2. **Correction B — Relocate regression tests into repository layout (`python-all-attribute/test_vehicles.py`)**:
   - Moved all nine `Car` regression tests from `work/R32-T001/test_car.py` to `python-all-attribute/test_vehicles.py` next to `vehicles.py`, updated `VEHICLES_PATH` resolution to `Path(__file__).resolve().parent / "vehicles.py"`, updated all source-line references to match the documented `vehicles.py`, and removed `work/R32-T001/test_car.py`.
3. **Correction C — Update check runner (`work/R32-T001/check.py`)**:
   - Updated `check.py` to discover and execute `python-all-attribute/test_vehicles.py` directly, while preserving failure propagation for assertion failures, errors, missing/zero discovered tests, and all-skipped test runs.
4. **Documentation & Evidence Refresh**:
   - Updated `work/R32-T001/README.md` and `work/R32-T001/evidence.txt`, preserving historical pre-correction baseline context (`77dcf08f`) separately from the post-correction verification runs.

## Updated `Car` Contract and Source-Line References

Inspection of the updated `python-all-attribute/vehicles.py` (29 lines total) establishes:

- **Line 1**: `__all__ = ["Car", "Truck"]` — `Car` is explicitly exported in the module's `__all__` list.
- **Line 4**: `class Car:` — Defines no custom `__init__`, inheriting `object.__init__(self)` with zero constructor parameters, zero instance attributes (`{}`), and no `stdout` side effects.
- **Lines 5–9**: Class docstring documenting `Car`'s contract (`Car()` takes no arguments; `start()`, `drive()`, and `stop()` each print one fixed line, return `None`, and do not modify the instance).
- **Lines 11–12**: `def start(self): print("The car is starting")` — Takes no explicit arguments beyond `self`, writes `"The car is starting\n"` to `stdout`, mutates no instance attributes, and implicitly returns `None`.
- **Lines 14–15**: `def drive(self): print("The car is driving")` — Takes no explicit arguments beyond `self`, writes `"The car is driving\n"` to `stdout`, mutates no instance attributes, and implicitly returns `None`.
- **Lines 17–18**: `def stop(self): print("The car is stopping")` — Takes no explicit arguments beyond `self`, writes `"The car is stopping\n"` to `stdout`, mutates no instance attributes, and implicitly returns `None`.
- **Lines 21–29**: `class Truck:` — Sibling exported class (unmodified, out of scope for `R32-T001`).
- **External dependencies and I/O**: Zero imports; the only I/O is built-in `print(...)` to `sys.stdout`.

## Fixture Selection and Justification

Because `Car()` and its three public methods (`start()`, `drive()`, `stop()`) accept **no explicit input parameters**, there are no numeric, string, or collection arguments to vary. Instead, the meaningful input domain consists of:

1. **Instantiation** (`Car()`)
2. **Single method invocations** (`start()`, `drive()`, `stop()`)
3. **Ordered and repeated method-call sequences** on a single `Car` instance (`start() -> drive() -> stop()`, and `start() -> start()`), verifying ordering, independence across calls, absence of hidden state transitions, and cumulative `stdout` output.

### Literal Inputs and Independently Specified Expectations

| Fixture | Literal Input | Expected `stdout` | Expected Return(s) | Expected Instance Attributes | Source Precondition |
| --- | --- | --- | --- | --- | --- |
| Smallest valid construction | `Car()` | `""` | Instance of `Car` | `{}` | Lines 4–9 |
| Smallest valid operation | `Car().start()` | `"The car is starting\n"` | `None` | `{}` | Lines 4, 11–12 |
| Single `drive()` | `Car().drive()` | `"The car is driving\n"` | `None` | `{}` | Lines 4, 14–15 |
| Single `stop()` | `Car().stop()` | `"The car is stopping\n"` | `None` | `{}` | Lines 4, 17–18 |
| Ordinary sequence | `car = Car(); car.start(); car.drive(); car.stop()` | `"The car is starting\nThe car is driving\nThe car is stopping\n"` | `(None, None, None)` | `{}` | Lines 4–18 |
| Repeated-operation boundary | `car = Car(); car.start(); car.start()` | `"The car is starting\nThe car is starting\n"` | `(None, None)` | `{}` | Lines 11–12 |
| Public export contract | `vehicles.__all__` and `Car` methods | N/A | `__all__ == ["Car", "Truck"]`, `Car` exported, zero-arg constructor and `(self)` methods | N/A | Lines 1, 4–18 |

All expectations are hardcoded directly in `python-all-attribute/test_vehicles.py` and never derived dynamically from `Car`.

## Relocated Regression Coverage (`python-all-attribute/test_vehicles.py`)

`python-all-attribute/test_vehicles.py` resolves `VEHICLES_PATH = Path(__file__).resolve().parent / "vehicles.py"`, loads only `python-all-attribute/vehicles.py` via `importlib.util.spec_from_file_location` (avoiding accidental imports of sibling modules in `python-all-attribute/`), captures `sys.stdout` with `unittest.mock.patch("sys.stdout", new_callable=io.StringIO)`, never mocks `Car` methods, and implements all 9 focused tests in `TestCarRegression`:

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

## Testing Framework Decision and Check Runner (`work/R32-T001/check.py`)

`requirements.txt` specifies only `ruff==0.14.1` and includes no external test runner (`pytest` is not configured or installed), so Python's standard-library `unittest` remains the native framework.

`work/R32-T001/check.py` resolves `REPO_ROOT = Path(__file__).resolve().parents[2]` and targets only `python-all-attribute/test_vehicles.py` (`TEST_FILE.name` inside `python-all-attribute/`), does not depend on the removed `work/R32-T001/test_car.py`, reports the executed test count, and returns nonzero (`1`) if `test_vehicles.py` is missing, discovers zero tests, skips all tests (`executed == 0`), or encounters any failure or error.

Run via the required runner from the repository root:

```sh
python3 work/R32-T001/check.py
```

Run the relocated suite directly with `unittest`:

```sh
python3 -m unittest -v python-all-attribute/test_vehicles.py
```

## Historical Baseline vs. Post-Correction Outcomes

### Historical Pre-Correction Baseline (Commit `77dcf08f`)

- Before instructor-review edits, `python3 work/R32-T001/check.py` executed `work/R32-T001/test_car.py` against the undocumented `Car` implementation: 9 tests executed, 9 passed, 0 failures, 0 errors, exit code `0`.

### Current Post-Correction Results (Working Tree on `R32-T001`)

- **Direct `unittest`** (`python3 -m unittest -v python-all-attribute/test_vehicles.py`): 9 tests executed, 9 passed, 0 failures, 0 errors, exit code `0`.
- **Required Check Runner** (`python3 work/R32-T001/check.py`): 9 tests executed, 9 passed, 0 failures, 0 errors, `skipped=0`, exit code `0`.
- **Ruff `0.14.1` Verification** (isolated temporary venv):
  - `ruff check python-all-attribute/vehicles.py python-all-attribute/test_vehicles.py work/R32-T001/check.py`: `All checks passed!`, exit code `0`.
  - `ruff format --check python-all-attribute/vehicles.py python-all-attribute/test_vehicles.py work/R32-T001/check.py`: `3 files already formatted`, exit code `0`.
- **Production Behaviour Status**: **Unchanged.** `git diff python-all-attribute/vehicles.py` adds only the 6-line `Car` docstring (lines 5–9 plus blank separator line 10); no functional code changed. Passing these tests confirms only the tested contract and fixtures and does not prove the absence of all possible defects.

## Failure-Propagation Verification (New File Layout)

Verified in isolated `/tmp` copies mirroring `python-all-attribute/{vehicles.py,test_vehicles.py}` and `work/R32-T001/check.py`:

1. **Assertion failure**: Modifying `"The car is starting"` to `"The car is idling"` in the temporary `vehicles.py` failed 3 tests (`test_start_exact_output`, `test_ordinary_operation_sequence_and_output_order`, `test_repeated_operation_boundary`), reported `executed=9, failures=3, errors=0, skipped=0, exit_code=1`, and exited with status `1`.
2. **Missing / zero discovered tests**: Removing `test_vehicles.py` in a temporary copy caused `check.py` to print `ERROR: Zero regression tests discovered; missing .../python-all-attribute/test_vehicles.py.` to `stderr` and exit with status `1` (and an empty `test_vehicles.py` also triggers `ERROR: Zero regression tests discovered` and exits `1`).
3. **All-skipped execution**: Decorating `TestCarRegression` with `@unittest.skip(...)` in a temporary copy caused `check.py` to print `ERROR: All discovered regression tests were skipped.`, report `Summary: executed=9, failures=0, errors=0, skipped=9, exit_code=1`, and exit with status `1`.

See `work/R32-T001/evidence.txt` for verbatim command transcripts.

## Limitations

- **Test-scope boundary**: Passing the 9 regression tests in `python-all-attribute/test_vehicles.py` verifies only the documented `Car` public interface, outputs, return values, and lack of instance mutation under the tested fixtures. Passing tests do **not** prove the absence of all possible defects.
- **Inherited `dircheck.py` CI conflict**: The repository's inherited `.github/workflows/dircheck.py` (executed by `.github/workflows/linters.yml`) enforces `^[-a-z0-9]{5,}\Z` on every top-level directory and requires a `README.md` directly inside each top-level directory. Because `"work"` is 4 characters long and the course workflow requires `work/R32-T001/` (with `README.md` inside `work/R32-T001/`), `python3 .github/workflows/dircheck.py` exits with code `1` (`work: ensure folder name only uses lowercase letters, numbers, and hyphens` and `work: no README.md found`). This inherited rule was intentionally left unmodified; `python-all-attribute/` itself already satisfies `dircheck.py`.
- **Sibling class out of scope**: `Truck` in `python-all-attribute/vehicles.py` is outside the scope of `R32-T001` (`Target class: Car`).
