from typing import Dict
import numpy as np
import pandas as pd


def compute_laspeyres_index(price_df: pd.DataFrame, weights: Dict[str, float]) -> pd.DataFrame:
    """Compute a simple Laspeyres index over time given category series and base weights.

    price_df columns:
      - date: pandas.Timestamp
      - category: str (e.g., "rent", "food_home")
      - index_value: numeric (price index, base arbitrary)
    weights:
      - mapping category -> share (sums ~ 1.0)
    Returns:
      DataFrame with columns [date, coli] normalized to 100 at the first date.
    """
    df = price_df.copy()
    df = df.pivot(index="date", columns="category", values="index_value").sort_index()
    for cat, w in weights.items():
        if cat not in df.columns:
            df[cat] = pd.NA
    df = df[list(weights.keys())]
    # Weighted sum across categories
    coli_raw = (df * pd.Series(weights)).sum(axis=1, min_count=1)
    coli = coli_raw / coli_raw.iloc[0] * 100.0
    return coli.reset_index().rename(columns={0: "coli"})


def contribution_to_change(price_df: pd.DataFrame, weights: Dict[str, float]) -> pd.DataFrame:
    """Compute category contributions to log change in COLI between consecutive months."""
    df = price_df.copy()
    df = df.pivot(index="date", columns="category", values="index_value").sort_index()
    df = df[list(weights.keys())]
    # Use natural log differences; ignore nonpositive or missing values safely
    safe = df.copy()
    safe = safe.where(safe > 0)
    dlog = np.log(safe) - np.log(safe.shift(1))
    contrib = dlog.multiply(pd.Series(weights), axis=1)
    contrib = contrib.reset_index().melt(id_vars=["date"], var_name="category", value_name="contribution")
    return contrib.dropna(subset=["contribution"]) 


