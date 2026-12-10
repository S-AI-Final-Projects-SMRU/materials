# R32-T003 — Independent Reference Comparison for `basic-input-output-in-python/greeter.py`

> **Note:** `work/` contains coursework artifacts and must **not** be included in any later upstream PR.

## Task Objective

Implement an independent-reference comparison test suite (`basic-input-output-in-python/test_greeter.py`), a verification runner (`work/R32-T003/check.py`), and source documentation in `basic-input-output-in-python/greeter.py` for GitHub Issue #3 on branch `R32-T003`.

## Original Source Behaviour and Source-Line References

Original `basic-input-output-in-python/greeter.py` (2 lines):

- Line 1: `name = input("Please enter your name: ")`
- Line 2: `print("Hello", name, "and welcome!")`

After adding the module docstring (lines 1–9), the executable statements are at:

- Line 11: `name = input("Please enter your name: ")`
- Line 12: `print("Hello", name, "and welcome!")`

## Public Input / Output Contract

- **Execution model:** Top-level script (not a callable function); executes immediately on import or `runpy.run_path(..., run_name="__main__")`.
- **Input:** Reads one line from `sys.stdin` via `input("Please enter your name: ")`, returning `str` with the trailing newline stripped.
- **Prompt:** Exact literal `"Please enter your name: "` (including the trailing space).
- **Output:** Writes `"Hello"`, `name`, and `"and welcome!"` to `sys.stdout` via `print()`, using default `sep=" "` and `end="\n"`.
- **State & mutation:** `name` is an immutable `str`; `sys.stdin` is consumed by one line, while the `str` value itself is preserved verbatim without stripping, case-folding, or validation.

## Smallest and Ordinary Fixtures

- **Smallest valid input:** `""` (empty line, not EOF) -> `"Hello  and welcome!\n"`
- **Ordinary fixture:** `"Alice"` -> `"Hello Alice and welcome!\n"`

## Independent Reference-Table Methodology

All 22 expected greeting strings in `basic-input-output-in-python/test_greeter.py` are hardcoded as literal strings in `REFERENCE_CASES`. No f-strings, string concatenation with the input, or calls to `greeter.py` are used to compute expected greetings.

## Literal Test Input Domain & Expected-Result Reasoning

The 22 cases cover empty input, single character, ordinary names, case sensitivity (`"alice"`, `"ALICE"`), leading/trailing/internal spaces, punctuation (`"O'Neil"`, `"Anne-Marie"`, `"!"`), digits (`"123"`, `"A1"`), Unicode (`"Éva"`, `"李"`, `"🙂"`), and embedded tab (`"A\tB"`). Because `input()` returns arbitrary decoded `str` lines and `print()` writes them verbatim with `sep=" "`, all whitespace, case, punctuation, and Unicode characters are preserved.

## External I/O Isolation

Each test case creates fresh `io.StringIO(raw_input + "\n")` for `sys.stdin` and `io.StringIO()` for `sys.stdout`, runs `runpy.run_path(str(GREETER_PATH), run_name="__main__")`, and restores `sys.stdin`/`sys.stdout` in a `finally` block. `io.StringIO` does not emulate interactive terminal input echo, so captured stdout contains only the prompt and printed greeting.

## Baseline and Final Outcomes

- **Baseline (unchanged `greeter.py`):** Ran baseline reference comparison tests covering 22 reference comparisons; 0 mismatches, 0 errors.
- **Final (with module docstring in `greeter.py`):** Ran 23 unittest methods (22 individual `test_ref_*` reference methods + 1 `test_repeated_execution_has_no_state_leakage` method), covering 22 actual reference comparisons (`available_fixtures=22, ref_attempted=22, ref_completed=22, ref_passed=22, ref_skipped=0`); all passed.

## Source Documentation Changes

Added a module-level docstring to `basic-input-output-in-python/greeter.py` explaining the prompt, verbatim name preservation, spacing/newline behaviour, and the representative example `Alice -> Hello Alice and welcome!`. Functional statements were not modified.

## Actual Commands and Environment Reproduction

```sh
python3 -m venv $HOME/.venvs/r32_t003
source $HOME/.venvs/r32_t003/bin/activate
python -m pip install ruff==0.14.1
python3 work/R32-T003/check.py
python3 -m unittest discover -s basic-input-output-in-python -p "test_greeter.py" -v
ruff check basic-input-output-in-python/greeter.py basic-input-output-in-python/test_greeter.py work/R32-T003/check.py
ruff format --check basic-input-output-in-python/greeter.py basic-input-output-in-python/test_greeter.py work/R32-T003/check.py
python3 .github/workflows/dircheck.py
```

## Failure-Propagation Results

Verified against isolated temporary copies that `check.py` exits with code `1` for:
1. Greeting regression (`"Hello"` -> `"Hi"`)
2. Whitespace stripping regression (`input(...).strip()`)
3. Missing `test_greeter.py`
4. Zero discovered tests
5. All-skipped test execution
6. Only reference comparisons skipped (`@unittest.skip("probe")`) while `test_repeated_execution_has_no_state_leakage` still passes

## Remaining Limitations

- `io.StringIO` does not emulate interactive terminal echo or EOF (`EOFError` on empty stream without newline).
- `.github/workflows/dircheck.py` flags `work/` because `work/` is a coursework directory outside upstream PR scope.
