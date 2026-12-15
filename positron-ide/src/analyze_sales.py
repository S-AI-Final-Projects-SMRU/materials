# %%
"""Analyze cleaned sales records and plot median order values.

Supported input contract:
- Reads `Path.cwd() / "data/sales_clean.csv"` with `order_date` parsed as
  dates.
- Requires at least 1 complete row with columns: `order_date`,
  `order_number`, `product_category`, `order_type`, `quantity`,
  `unit_price`, and `sale_price` (numeric `quantity`, `unit_price`,
  `sale_price`).
- Supports 1 or more `product_category` and `order_type` groups; odd or
  even group sizes compute `median` of `sale_price`, and missing
  category/order-type combinations yield `NaN` in `chart_data`.

Outputs and side effects:
- Prints descriptive statistics, `order_type` frequencies, and
  `order_summary` to `stdout` without mutating `sales`.
- Builds a bar chart via `chart_data.plot.bar(...)` and calls `plt.show()`.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

PROJECT_ROOT = Path.cwd()

sales = pd.read_csv(
    PROJECT_ROOT / "data/sales_clean.csv",
    parse_dates=["order_date"],
)

# %%
print(sales[["quantity", "unit_price", "sale_price"]].describe().round(2))
print(sales["order_type"].value_counts())

# %%
order_summary = sales.groupby(
    ["product_category", "order_type"],
    as_index=False,
).agg(
    orders=("order_number", "size"),
    median_order_value=("sale_price", "median"),
)

print(order_summary.round(2).to_string(index=False))

# %%
chart_data = order_summary.pivot(
    index="product_category",
    columns="order_type",
    values="median_order_value",
)

ax = chart_data.plot.bar(rot=0, figsize=(8, 4))
ax.set(xlabel="Product category", ylabel="Median order value")
ax.set_title("Retail and Wholesale Order Values")
plt.tight_layout()
plt.show()
