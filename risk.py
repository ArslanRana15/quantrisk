from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).with_name("prices.csv")


def load(source=DATA):
    prices = pd.read_csv(source, index_col="Date", parse_dates=True)
    if prices.isna().any().any() or (prices <= 0).any().any():
        raise ValueError("Prices must be present and positive")
    return prices.pct_change().iloc[1:]


if __name__ == "__main__":
    r = load()
    print(r.shape)
    print(r.head())