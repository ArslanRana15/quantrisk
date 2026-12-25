from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).with_name("prices.csv")


def load(source=DATA):
    prices = pd.read_csv(source, index_col="Date", parse_dates=True)
    if prices.isna().any().any() or (prices <= 0).any().any():
        raise ValueError("Prices must be present and positive")
    return prices.pct_change().iloc[1:]


def weights(a):
    if not 0 <= a <= 1:
        raise ValueError("Weight of A must be between 0 and 1")
    return np.array([a, 0.6 * (1 - a), 0.4 * (1 - a)])


def portfolio_returns(returns, w):
    return returns.to_numpy() @ w


def value_path(daily):
    growth = np.cumprod(1 + daily)
    return np.concatenate([[1.0], growth])


def max_drawdown(path):
    peak = np.maximum.accumulate(path)
    return float((path / peak - 1).min())


def stress(a, shock, value=100_000):
    if not -1 <= shock <= 1:
        raise ValueError("Shock must be between -1 and 1")
    return float(value * weights(a)[0] * shock)


if __name__ == "__main__":
    r = load()
    print(r.shape)
    print(r.head())

    w = weights(0.4)
    print(w)
    daily = portfolio_returns(r, w)
    print(daily.shape)
    print(daily[:3])

    print(value_path(np.array([-0.1, 0.1])))
    path = value_path(daily)
    print(len(path), path[-1])

    print(max_drawdown(np.array([100, 120, 90, 110])))
    print(max_drawdown(path))

    print(stress(0.4, -0.10))