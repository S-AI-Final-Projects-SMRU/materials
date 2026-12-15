# R32-T002 — Boundary Testing for `positron-ide/src/analyze_sales.py`

## Task Objective

- **Task ID**: `R32-T002`
- **Issue**: `#2`
- **Task Type**: Boundary cases
- **Organisation Repository**: `https://github.com/S-AI-Final-Projects-SMRU/materials`
- **Personal Fork**: `https://github.com/Jabeer0018/materials`
- **Base Branch**: `master`
- **Task Branch**: `R32-T002`
- **Target Source**: `positron-ide/src/analyze_sales.py`
- **Repository-Native Test Suite**: `positron-ide/src/test_analyze_sales.py`
- **Required Check Runner**: `work/R32-T002/check.py`

> **Note on `work/` Scope**: `work/R32-T002/` contains course-specific documentation, execution evidence, and the check runner. It must **not** be included in any later contribution to the original upstream `realpython/materials` repository.

## Environment Setup and Dependency Installation

`positron-ide/pyproject.toml` pins the supported Python version and dependencies (`requires-python = ">=3.14,<3.15"`, `pandas==3.0.5`, `matplotlib==3.11.2`, `nbformat==5.11.1`). Only `pandas` and `matplotlib` are imported at runtime by `analyze_sales.py` and `test_analyze_sales.py`.

From a fresh environment at the repository root:

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r work/R32-T002/requirements.txt
python3 work/R32-T002/check.py
python3 work/R32-T002/check.py
```

Ensure `pip install` and `python3 work/R32-T002/check.py` use the same Python interpreter/virtual environment. If `pandas` or `matplotlib` is missing, `check.py` prints a diagnostic with the exact install command to `stderr` and exits with code `1`.

- **Runtime dependencies (required)**: `pandas==3.0.5`, `matplotlib==3.11.2`
- **Other manifest / optional dev tools (not required to run `check.py`)**: `nbformat==5.11.1` (listed in `positron-ide/pyproject.toml` for notebooks) and `ruff==0.14.1` (root `requirements.txt` for linting/formatting)

## Original Source Behaviour

`positron-ide/src/analyze_sales.py` is a top-level cell-delimited (`# %%`) analysis and plotting script (40 lines originally, 59 lines after adding the contract docstring):

- **Input path & date parsing** (lines 26, 28–31): sets `PROJECT_ROOT = Path.cwd()` and calls `pd.read_csv(PROJECT_ROOT / "data/sales_clean.csv", parse_dates=["order_date"])`.
- **Descriptive statistics & frequencies** (lines 34–35): prints `sales[["quantity", "unit_price", "sale_price"]].describe().round(2)` and `sales["order_type"].value_counts()`.
- **Grouping & aggregation** (lines 38–46): groups `sales` by `["product_category", "order_type"]` with `as_index=False`, computing `orders=("order_number", "size")` and `median_order_value=("sale_price", "median")`, then prints `order_summary.round(2).to_string(index=False)`.
- **Pivoting & plotting** (lines 49–59): pivots `order_summary` (`index="product_category"`, `columns="order_type"`, `values="median_order_value"`), plots a bar chart (`chart_data.plot.bar(rot=0, figsize=(8, 4))`), sets labels/title, calls `plt.tight_layout()`, and calls `plt.show()`.
- **External dependencies**: `pathlib.Path`, `pandas==3.0.5`, and `matplotlib==3.11.2` (as specified in `positron-ide/pyproject.toml`).

## Supported Input / Output Contract

- **Supported input**: At least 1 complete row in `Path.cwd() / "data/sales_clean.csv"` with all 7 required columns: `order_date`, `order_number`, `product_category`, `order_type`, `quantity`, `unit_price`, and `sale_price` (numeric `quantity`, `unit_price`, `sale_price`).
- **Outputs & side effects**: Prints descriptive summary, `order_type` frequencies, and `order_summary` to `stdout`; constructs `order_summary` and `chart_data` without mutating `sales`; renders a bar chart and calls `plt.show()`.

## Boundary Analysis Table

| Input Dimension | Valid Interior | Smallest Supported Boundary | Adjacent Value | Explicitly Unsupported / Unspecified | Source-Line Evidence | Expected Observable Outcome |
| --- | --- | --- | --- | --- | --- | --- |
| Usable sales records | `>= 2` rows (e.g., 4 rows; Supported) | `1` complete row (Supported) | `2` rows (Supported) | `0` rows (Unsupported; unspecified by script: `pandas` 3.0.5 / `matplotlib` 3.11.2 raises `TypeError` at line 55) | Lines 7–10, 28–31, 55 | `orders >= 1` for supported `>= 1` rows; empty `(0, 0)` pivot fails in plotting dependency |
| Required CSV columns | All 7 required columns (Supported; extra columns ignored) | Exact 7 required columns (Supported) | N/A | Missing required column (Unsupported; unspecified by script: `pandas` propagates `KeyError` at line 34 for missing `sale_price` or `ValueError` at line 30 for missing `order_date`) | Lines 7–10, 30, 34 | Supported inputs succeed; missing columns propagate incidental `pandas` exceptions |
| `product_category` groups | `>= 2` categories (e.g., `Clothing`, `Electronics`) | `1` category (`Electronics`) | `2` categories | `NaN` category dropped by `groupby(..., dropna=True)` | Lines 38–44, 50 | `chart_data` has 1 row for 1 category; sorted index rows for multiple |
| `order_type` groups | `>= 2` order types (`Retail`, `Wholesale`) | `1` order type (`Retail`) | `2` order types | `NaN` order type omitted by `value_counts` and `groupby` | Lines 35, 38–44, 51 | `chart_data` has 1 column for 1 type; 2 columns for 2 types |
| Group size for median | Odd size `3` (`[100, 200, 900]` -> `200.0`) | Size `1` (`[100]` -> `100.0`) | Even size `2` (`[100, 300]` -> `200.0`) | Non-numeric `sale_price` (unspecified `pandas` error) | Lines 42–43 | `orders` matches row count; `median_order_value` equals true median |
| Pivot combinations | All `(category, order_type)` pairs present | Single cell `(1, 1)` | 3 of 4 pairs present (1 missing) | N/A | Lines 49–53 | Missing `(Clothing, Wholesale)` cell becomes `NaN` in `chart_data` |
| Input DataFrame mutation | Any valid `sales` DataFrame | 1-row `sales` DataFrame | 2-row `sales` DataFrame | N/A | Lines 34–53 | `sales` remains identical before and after script execution |

## Literal Fixture Inputs and Independent Expectations

| Fixture | Literal Input | Independent Expected Outcome |
| --- | --- | --- |
| Smallest complete dataset | 1 row: `(2025-01-01, 101, Electronics, Retail, 1, 100, 100)` | `orders=1`, `median_order_value=100.0`, `Retail=1`, `chart_data.shape == (1, 1)`, `chart_data.loc["Electronics", "Retail"] == 100.0` |
| Two-record adjacent even median | 2 rows: `(..., Electronics, Retail, ..., 100)` and `(..., Electronics, Retail, ..., 300)` | `orders=2`, `median_order_value=(100+300)/2 = 200.0` (distinct from `sum=400.0`), `chart_data.shape == (1, 1)` |
| Odd group size median | 3 rows: `(..., Electronics, Retail, ..., 100)`, `200`, `900` | `orders=3`, `median_order_value=200.0` (middle value, distinct from `mean=400.0` and `sum=1200.0`) |
| Ordinary 4-record & sparse pivot | `(Electronics, Retail, 100)`, `(Electronics, Retail, 300)`, `(Electronics, Wholesale, 200)`, `(Clothing, Retail, 80)` | `Clothing/Retail`: `orders=1, median=80.0`; `Electronics/Retail`: `orders=2, median=200.0`; `Electronics/Wholesale`: `orders=1, median=200.0`; `Retail=3`, `Wholesale=1`; `chart_data.loc["Clothing", "Wholesale"]` is `NaN` |
| Non-mutation check | 2-row copy-checked `sales` DataFrame | `sales_df` equals its pre-execution deep copy (`assert_frame_equal`) |
| Real CSV path & `parse_dates` | 1-row CSV written to `tmp_path / "data/sales_clean.csv"` with patched `Path.cwd` | `sales["order_date"]` has datetime64 dtype; `chart_data.loc["Electronics", "Retail"] == 100.0` |
| Zero-row empty DataFrame | 0-row DataFrame with all 7 required columns and proper dtypes | Raises `TypeError` during plotting at line 55 (observed dependency behaviour, not an application-level guarantee; exact message not asserted) |
| Missing column boundary | 1-row DataFrame missing `"sale_price"` | Raises `KeyError` at line 34 (characterized as incidental `pandas` behaviour, not an application contract) |

## Testing Strategy and External I/O Isolation

- **Module-level execution**: `positron-ide/src/test_analyze_sales.py` uses `runpy.run_path(str(SCRIPT_PATH), run_name="__main__")` to run the real script top-to-bottom without modifying its structure.
- **External I/O isolation**:
  - Uses `matplotlib.use("Agg")` and patches `matplotlib.pyplot.show` so no GUI window opens; closes all figures in `finally: plt.close("all")`.
  - Captures `sys.stdout` via `unittest.mock.patch("sys.stdout", new_callable=io.StringIO)`.
  - For DataFrame-level fixtures, `pandas.read_csv` is patched to return a typed literal `DataFrame` (and its call arguments `Path.cwd() / "data/sales_clean.csv", parse_dates=["order_date"]` are asserted). Because `pd.read_csv` is mocked in those fixtures, CSV parsing itself is not tested by them; `test_csv_file_boundary_with_real_read_csv` tests real `pd.read_csv` against a temporary CSV file separately.
  - Core `pandas` operations (`describe`, `value_counts`, `groupby`, `agg`, `median`, `pivot`) are never mocked.

## Production Code Changes and Justification

- **Modified**: `positron-ide/src/analyze_sales.py` — added only the module-level boundary contract docstring (lines 2–19).
- **No functional changes**: All 7 baseline tests passed against the unchanged script at commit `e95c6b40`, so no validation guards or behavioural changes were needed. Notebook cell markers (`# %%`), printed outputs, grouping, pivoting, and plotting behaviour are preserved identically.

## Exact Commands and Actual Test Outcomes

- **Baseline run (before docstring edit, commit `e95c6b40`)**:
  - Historical baseline (original line numbers before 19-line docstring: `read_csv` lines 9–12, `describe`/`value_counts` lines 15–16, `groupby` lines 19–25, `pivot` lines 30–34, `plot.bar` line 36): `Ran 7 tests in 0.235s` (`OK`, `exit_code=0`)
- **Post-edit direct `unittest`**:
  - `python3 -m unittest -v positron-ide/src/test_analyze_sales.py` (with activated isolated venv) → `Ran 6 valid-input tests` (`OK`, `exit_code=0`)
- **Required check runner**:
  - `python3 work/R32-T002/check.py` (with activated isolated venv) → `Ran 6 valid-input tests`, `Summary: discovered=8, run=8, passed=8, failed=0, errors=0, skipped=0, exit_code=0`
- **Ruff `0.14.1` checks**:
  - `ruff check` and `ruff format --check` on `positron-ide/src/analyze_sales.py`, `positron-ide/src/test_analyze_sales.py`, and `work/R32-T002/check.py` → `All checks passed!`, `3 files already formatted`, `exit_code=0`.

## Failure-Propagation Verification

Verified in isolated `/tmp` copies without modifying tracked production code:

1. **Broken aggregation**: Replacing `"median"` with `"sum"` in the temporary `analyze_sales.py` caused 4 tests (`test_smallest_single_record_boundary`, `test_two_record_adjacent_even_median_boundary`, `test_odd_group_size_median_boundary`, `test_ordinary_multi_group_and_sparse_pivot_boundary`) to fail (`failed=4, exit_code=1`).
2. **Missing / zero discovered tests**: Removing or emptying `test_analyze_sales.py` caused `check.py` to print `ERROR: Zero regression tests discovered...` to `stderr` and exit `1`.
3. **All-skipped execution**: Decorating `TestAnalyzeSalesBoundaries` with `@unittest.skip(...)` caused `check.py` to print `ERROR: All discovered regression tests were skipped.` and exit `1` (`skipped=8, exit_code=1`).

## Unsupported / Undefined Behaviour and Known Limitations

- **Empty input & malformed types**: Empty CSV (`0` rows) or non-numeric `sale_price` are outside the supported contract and fail in `pandas`/`matplotlib` without custom error wrapping.
- **Inherited `dircheck.py` conflict**: `.github/workflows/dircheck.py` flags `work/` (`EXIT_CODE=1`) because `"work"` is 4 characters long (regex requires `5+`) and has no `work/README.md`. Retained unmodified per rules; `positron-ide/` passes `dircheck.py`.
- **Environment dependency**: Running `positron-ide/src/analyze_sales.py` and its tests requires `pandas==3.0.5` and `matplotlib==3.11.2` installed in the same environment as `python3 work/R32-T002/check.py` (verified in a clean temporary venv).
- **Scope boundary**: Passing tests verify only the tested boundary fixtures and do not prove the absence of all possible defects.
