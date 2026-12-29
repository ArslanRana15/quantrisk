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


def daily_volatility(returns, w):
    X = returns.to_numpy()
    X = X - X.mean(axis=0)
    cov = X.T @ X / (len(X) - 1)
    return float(np.sqrt(w @ cov @ w))


def var95(daily):
    return float(np.quantile(-daily, 0.95))


def stress(a, shock, value=100_000):
    if not -1 <= shock <= 1:
        raise ValueError("Shock must be between -1 and 1")
    return float(value * weights(a)[0] * shock)


def analyse(returns, a=0.5):
    w = weights(a)
    daily = portfolio_returns(returns, w)
    path = value_path(daily)
    return {
        "observations": len(daily),
        "total_return": float(path[-1] - 1),
        "annual_vol": daily_volatility(returns, w) * 252 ** 0.5,
        "daily_var95": var95(daily),
        "max_drawdown": max_drawdown(path),
    }


if __name__ == "__main__":
    results = analyse(load(), 0.4)
    for name, number in results.items():
        print(name, number)
    print("stress", stress(0.4, -0.10))