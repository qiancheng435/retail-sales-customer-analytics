"""Independent pandas check of the ordered SQL segment rules."""

import numpy as np
import pandas as pd


def score(values: pd.Series) -> pd.Series:
    """Map ascending values to SQL percent-rank bands, preserving ties."""
    rank = (values.rank(method="min") - 1) / max(len(values) - 1, 1)
    return 1 + np.floor(4.999 * rank).astype(int)


def classify(frame: pd.DataFrame) -> pd.Series:
    """Return the first applicable label for each scored household."""
    r, f, m = frame.rs, frame.fs, frame.ms
    labels = np.select(
        [
            (r >= 4) & (f >= 4) & (m >= 4),
            (r <= 2) & ((f >= 4) | (m >= 4)),
            r == 1,
            f >= 4,
            (r >= 4) & (f <= 2),
            (r >= 3) & ((f >= 3) | (m >= 3)),
        ],
        [
            "Champions",
            "At Risk",
            "Hibernating",
            "Loyal",
            "Recent",
            "Potential Loyalists",
        ],
        default="Other",
    )
    return pd.Series(labels, index=frame.index)


def snapshot(baskets: pd.DataFrame, cutoff: pd.Timestamp) -> pd.DataFrame:
    """Score observed shoppers through the inclusive cutoff using one row per basket."""
    history = baskets.loc[baskets.dt <= cutoff]
    rfm = history.groupby("household_id").agg(
        last=("dt", "max"), f=("dt", "size"), m=("revenue", "sum")
    )
    rfm["r"] = (cutoff - rfm["last"]).dt.days
    rfm["rs"], rfm["fs"], rfm["ms"] = (
        6 - score(rfm.r),
        score(rfm.f),
        score(rfm.m.round(2)),
    )
    rfm["segment"] = classify(rfm)
    return rfm
