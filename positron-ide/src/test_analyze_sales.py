"""Focused boundary-case regression tests for positron-ide/src/analyze_sales.py.

Task: R32-T002 (Issue #2)
Target source: positron-ide/src/analyze_sales.py
"""

import io
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
from pandas.testing import assert_frame_equal

SCRIPT_PATH = Path(__file__).resolve().parent / "analyze_sales.py"


def make_sales_df(rows):
    """Build a literal sales DataFrame with all 7 required columns."""
    columns = [
        "order_date",
        "order_number",
        "product_category",
        "order_type",
        "quantity",
        "unit_price",
        "sale_price",
    ]
    df = pd.DataFrame(rows, columns=columns)
    df["order_date"] = pd.to_datetime(df["order_date"])
    return df


def run_analyze_sales_with_df(sales_df):
    """Execute analyze_sales.py in isolation with mocked read_csv and show."""
    with (
        patch("pandas.read_csv", return_value=sales_df) as mock_read_csv,
        patch("matplotlib.pyplot.show") as mock_show,
        patch("sys.stdout", new_callable=io.StringIO) as stdout_buf,
    ):
        try:
            namespace = runpy.run_path(str(SCRIPT_PATH), run_name="__main__")
        finally:
            plt.close("all")
    return namespace, stdout_buf.getvalue(), mock_read_csv, mock_show


class TestAnalyzeSalesBoundaries(unittest.TestCase):
    """Boundary-case regression suite for analyze_sales.py."""

    def test_smallest_single_record_boundary(self):
        """Verify 1-record boundary: count=1, median=100, chart shape=(1, 1).

        Source preconditions (positron-ide/src/analyze_sales.py):
        - Lines 26, 28-31: reads Path.cwd() / "data/sales_clean.csv" with
          parse_dates=["order_date"].
        - Lines 34-35: describes numeric columns and prints order_type counts.
        - Lines 38-44: groups by ["product_category", "order_type"], computing
          orders=("order_number", "size") and median_order_value.
        - Lines 49-59: pivots to chart_data, plots bar chart, calls plt.show.
        Note: pd.read_csv is mocked to return a typed DataFrame, so CSV
        parsing itself is not exercised by this fixture.
        """
        sales_df = make_sales_df(
            [
                ("2025-01-01", 101, "Electronics", "Retail", 1, 100, 100),
            ]
        )

        ns, stdout, mock_read_csv, mock_show = run_analyze_sales_with_df(
            sales_df
        )

        mock_read_csv.assert_called_once_with(
            Path.cwd() / "data/sales_clean.csv",
            parse_dates=["order_date"],
        )
        mock_show.assert_called_once_with()

        expected_summary = pd.DataFrame(
            {
                "product_category": ["Electronics"],
                "order_type": ["Retail"],
                "orders": [1],
                "median_order_value": [100.0],
            }
        )
        assert_frame_equal(ns["order_summary"], expected_summary)

        expected_chart = pd.DataFrame(
            {"Retail": [100.0]},
            index=pd.Index(["Electronics"], name="product_category"),
        )
        expected_chart.columns.name = "order_type"

        self.assertEqual(ns["chart_data"].shape, (1, 1))
        assert_frame_equal(ns["chart_data"], expected_chart)
        self.assertRegex(stdout, r"count\s+1\.0+\s+1\.0+\s+1\.0+")
        self.assertRegex(stdout, r"mean\s+1\.0+\s+100\.0+\s+100\.0+")
        self.assertRegex(stdout, r"Retail\s+1")
        self.assertIn("Electronics", stdout)

    def test_two_record_adjacent_even_median_boundary(self):
        """Verify 2-record adjacent boundary in one group (even median=200.0).

        Source preconditions (positron-ide/src/analyze_sales.py):
        - Lines 38-44: size=2 and median of [100, 300] is (100 + 300) / 2
          = 200.0 (distinguishing median from sum=400.0).
        """
        sales_df = make_sales_df(
            [
                ("2025-01-01", 101, "Electronics", "Retail", 1, 100, 100),
                ("2025-01-02", 102, "Electronics", "Retail", 3, 100, 300),
            ]
        )

        ns, _, _, mock_show = run_analyze_sales_with_df(sales_df)
        mock_show.assert_called_once_with()

        expected_summary = pd.DataFrame(
            {
                "product_category": ["Electronics"],
                "order_type": ["Retail"],
                "orders": [2],
                "median_order_value": [200.0],
            }
        )
        assert_frame_equal(ns["order_summary"], expected_summary)
        self.assertEqual(ns["chart_data"].shape, (1, 1))
        self.assertEqual(ns["chart_data"].loc["Electronics", "Retail"], 200.0)

    def test_odd_group_size_median_boundary(self):
        """Verify 3-record odd group size: median=200.0 != mean=400.0 != sum=1200.

        Source preconditions (positron-ide/src/analyze_sales.py):
        - Lines 42-43: orders=("order_number", "size"),
          median_order_value=("sale_price", "median").
        """
        sales_df = make_sales_df(
            [
                ("2025-01-01", 101, "Electronics", "Retail", 1, 100, 100),
                ("2025-01-02", 102, "Electronics", "Retail", 2, 100, 200),
                ("2025-01-03", 103, "Electronics", "Retail", 9, 100, 900),
            ]
        )

        ns, _, _, _ = run_analyze_sales_with_df(sales_df)

        expected_summary = pd.DataFrame(
            {
                "product_category": ["Electronics"],
                "order_type": ["Retail"],
                "orders": [3],
                "median_order_value": [200.0],
            }
        )
        assert_frame_equal(ns["order_summary"], expected_summary)
        self.assertEqual(ns["chart_data"].loc["Electronics", "Retail"], 200.0)

    def test_ordinary_multi_group_and_sparse_pivot_boundary(self):
        """Verify 4-record multi-group summary, frequencies, and NaN pivot cell.

        Source preconditions (positron-ide/src/analyze_sales.py):
        - Lines 35, 38-44, 49-57: value_counts on order_type, groupby median
          and size across 3 present groups, and pivot producing NaN for the
          missing (Clothing, Wholesale) combination.
        """
        sales_df = make_sales_df(
            [
                ("2025-01-01", 101, "Electronics", "Retail", 1, 100, 100),
                ("2025-01-02", 102, "Electronics", "Retail", 3, 100, 300),
                ("2025-01-03", 103, "Electronics", "Wholesale", 2, 100, 200),
                ("2025-01-04", 104, "Clothing", "Retail", 1, 80, 80),
            ]
        )

        ns, stdout, _, mock_show = run_analyze_sales_with_df(sales_df)
        mock_show.assert_called_once_with()

        expected_summary = pd.DataFrame(
            {
                "product_category": ["Clothing", "Electronics", "Electronics"],
                "order_type": ["Retail", "Retail", "Wholesale"],
                "orders": [1, 2, 1],
                "median_order_value": [80.0, 200.0, 200.0],
            }
        )
        assert_frame_equal(ns["order_summary"], expected_summary)

        expected_chart = pd.DataFrame(
            {
                "Retail": [80.0, 200.0],
                "Wholesale": [float("nan"), 200.0],
            },
            index=pd.Index(
                ["Clothing", "Electronics"], name="product_category"
            ),
        )
        expected_chart.columns.name = "order_type"

        self.assertEqual(ns["chart_data"].shape, (2, 2))
        assert_frame_equal(ns["chart_data"], expected_chart)
        self.assertTrue(pd.isna(ns["chart_data"].loc["Clothing", "Wholesale"]))

        # Verify descriptive statistics (line 34) and order_type
        # frequencies (line 35) in stdout.
        # quantity=[1,3,2,1] (mean=1.75), unit_price=[100,100,100,80]
        # (mean=95.0), sale_price=[100,300,200,80] (mean=170.0, 50%=150.0).
        self.assertRegex(stdout, r"count\s+4\.0+\s+4\.0+\s+4\.0+")
        self.assertRegex(stdout, r"mean\s+1\.75\s+95\.0+\s+170\.0+")
        self.assertRegex(stdout, r"50%\s+1\.50+\s+100\.0+\s+150\.0+")
        self.assertRegex(stdout, r"Retail\s+3")
        self.assertRegex(stdout, r"Wholesale\s+1")
        self.assertRegex(stdout, r"Clothing\s+Retail\s+1\s+80\.0")
        self.assertRegex(stdout, r"Electronics\s+Retail\s+2\s+200\.0")
        self.assertRegex(stdout, r"Electronics\s+Wholesale\s+1\s+200\.0")

        # Verify chart labels and title (lines 56-57).
        ax = ns["ax"]
        self.assertEqual(ax.get_xlabel(), "Product category")
        self.assertEqual(ax.get_ylabel(), "Median order value")
        self.assertEqual(ax.get_title(), "Retail and Wholesale Order Values")

    def test_input_dataframe_not_mutated(self):
        """Verify analyze_sales.py does not mutate the input sales DataFrame.

        Source preconditions (positron-ide/src/analyze_sales.py):
        - Lines 34-53: describe, value_counts, groupby.agg, and pivot are
          non-mutating operations.
        """
        sales_df = make_sales_df(
            [
                ("2025-01-01", 101, "Electronics", "Retail", 1, 100, 100),
                ("2025-01-02", 102, "Clothing", "Wholesale", 2, 50, 100),
            ]
        )
        expected_df = sales_df.copy(deep=True)

        run_analyze_sales_with_df(sales_df)

        assert_frame_equal(sales_df, expected_df)

    def test_csv_file_boundary_with_real_read_csv(self):
        """Verify real CSV loading via Path.cwd() / 'data/sales_clean.csv'.

        Source preconditions (positron-ide/src/analyze_sales.py):
        - Lines 26, 28-31: PROJECT_ROOT = Path.cwd(), pd.read_csv with
          parse_dates=["order_date"].
        """
        csv_text = (
            "order_date,order_number,product_category,order_type,"
            "quantity,unit_price,sale_price\n"
            "2025-01-01,101,Electronics,Retail,1,100,100\n"
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            data_dir = tmp_path / "data"
            data_dir.mkdir()
            (data_dir / "sales_clean.csv").write_text(
                csv_text, encoding="utf-8"
            )

            with (
                patch("pathlib.Path.cwd", return_value=tmp_path),
                patch("matplotlib.pyplot.show") as mock_show,
                patch("sys.stdout", new_callable=io.StringIO),
            ):
                try:
                    ns = runpy.run_path(str(SCRIPT_PATH), run_name="__main__")
                finally:
                    plt.close("all")

            mock_show.assert_called_once_with()
            self.assertTrue(
                pd.api.types.is_datetime64_any_dtype(ns["sales"]["order_date"])
            )
            self.assertEqual(
                ns["chart_data"].loc["Electronics", "Retail"], 100.0
            )

    def test_zero_row_empty_dataframe_unsupported_boundary(self):
        """Characterize 0-row empty DataFrame (unsupported boundary).

        Source preconditions (positron-ide/src/analyze_sales.py):
        - Lines 7-10: Supported contract requires at least 1 complete row.
        - Line 55: `chart_data.plot.bar(...)` on an empty (0, 0) pivot
          raises `TypeError: no numeric data to plot` under pandas 3.0.5 /
          matplotlib 3.11.2. This is incidental dependency behaviour, not
          a custom application-level validation contract.
        """
        empty_df = pd.DataFrame(
            {
                "order_date": pd.to_datetime([]),
                "order_number": pd.Series([], dtype="int64"),
                "product_category": pd.Series([], dtype="object"),
                "order_type": pd.Series([], dtype="object"),
                "quantity": pd.Series([], dtype="int64"),
                "unit_price": pd.Series([], dtype="int64"),
                "sale_price": pd.Series([], dtype="int64"),
            }
        )

        with self.assertRaisesRegex(TypeError, "no numeric data to plot"):
            run_analyze_sales_with_df(empty_df)

    def test_missing_required_column_raises_key_error(self):
        """Characterize missing required column ('sale_price') raising KeyError.

        Source preconditions (positron-ide/src/analyze_sales.py):
        - Lines 7-10: Supported contract requires all 7 columns.
        - Line 34: `sales[["quantity", "unit_price", "sale_price"]]`
          propagates Pandas' `KeyError` when `sale_price` is absent; this
          is incidental dependency behaviour rather than a custom
          application-level validation policy.
        """
        incomplete_df = pd.DataFrame(
            {
                "order_date": pd.to_datetime(["2025-01-01"]),
                "order_number": [101],
                "product_category": ["Electronics"],
                "order_type": ["Retail"],
                "quantity": [1],
                "unit_price": [100],
            }
        )

        with self.assertRaises(KeyError):
            run_analyze_sales_with_df(incomplete_df)


if __name__ == "__main__":
    unittest.main()
