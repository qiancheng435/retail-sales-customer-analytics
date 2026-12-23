"""Exact accounting bridge for comparable reporting periods."""

from itertools import permutations
import numpy as np
import pandas as pd

FACTORS = ["households", "frequency", "ticket"]


def periods(baskets: pd.DataFrame, key: pd.Series, expected) -> pd.DataFrame:
    """Aggregate one row per checkout. Mask changes across incomplete periods."""
    p = baskets.groupby(key).agg(
        cents=("cents", "sum"),
        households=("home", "nunique"),
        visits=("home", "size"),
        days=("dt", "nunique"),
    )
    p["sales"] = p.cents / 100
    p["frequency"] = p.visits / p.households.replace(0, np.nan)
    p["ticket"] = p.sales / p.visits.replace(0, np.nan)
    p["per_home"] = p.sales / p.households.replace(0, np.nan)
    p["daily"] = p.sales / p.days.replace(0, np.nan)
    p["complete"] = p.days == expected
    comparable = p.sales.where(p.complete)
    p["growth"] = comparable.pct_change(fill_method=None).replace(
        [np.inf, -np.inf], np.nan
    )
    p["rolling4"] = comparable.rolling(4).mean()
    np.testing.assert_allclose(
        p[FACTORS].prod(axis=1, skipna=False), p.sales, atol=0.005, rtol=0
    )
    return p


def paths(before: pd.Series, after: pd.Series) -> pd.DataFrame:
    """Return marginal dollars for every ordering. Average columns for Shapley values."""
    endpoints = np.array([[row[k] for k in FACTORS] for row in (before, after)], float)
    if not np.isfinite(endpoints).all() or (endpoints[:, :2] <= 0).any():
        raise ValueError("Both periods need active households and visits")
    results = {}
    for order in permutations(range(3)):
        state = endpoints[0].copy()
        changes = {}
        for index in order:
            previous = state.prod()
            state[index] = endpoints[1, index]
            changes[FACTORS[index]] = state.prod() - previous
        results[" → ".join(FACTORS[i] for i in order)] = changes
    table = pd.DataFrame(results).T
    np.testing.assert_allclose(
        table.sum(axis=1), np.diff(endpoints.prod(axis=1))[0], atol=0.005, rtol=0
    )
    return table
