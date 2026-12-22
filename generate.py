import numpy as np
import pandas as pd

rng = np.random.default_rng(21)
days = 252

market = rng.normal(0.0003, 0.007, days)
a = market + rng.normal(0, 0.008, days)
b = 0.7 * market + rng.normal(0, 0.006, days)
c = -0.1 * market + rng.normal(0.0001, 0.007, days)

returns = np.column_stack([a, b, c])
growth = np.vstack([np.ones(3), np.cumprod(1 + returns, axis=0)])
prices = 100 * growth

dates = pd.bdate_range("2025-01-02", periods=days + 1)
table = pd.DataFrame(prices, columns=["A", "B", "C"], index=dates)
table.index.name = "Date"
table.round(6).to_csv("prices.csv", date_format="%Y-%m-%d")
print(table.head())
print(len(table), "rows written")