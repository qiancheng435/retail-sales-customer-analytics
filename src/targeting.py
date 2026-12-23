"""Evaluate fixed rules. No model fitting or optimization on outcomes."""

import numpy as np
import pandas as pd


def compare(frame: pd.DataFrame, repeats: int = 200) -> pd.DataFrame:
    """Evaluate one cutoff at fixed capacity. Stable ID order breaks historical ties.

    Return one row per objective, rule and capacity. Random metrics average
    seeded permutations. All eligible nonbuyers stay in the evaluation.
    """
    panel = frame.sort_values("household_id").reset_index(drop=True)
    n = len(panel)
    sales = panel.future_sales.to_numpy()
    inactive = (~panel.bought90).to_numpy()
    value = np.zeros(n, bool)
    value[np.argsort(-sales, kind="stable")[: n // 5]] = True
    rng = np.random.default_rng(435)
    random = np.stack([rng.permutation(n) for _ in range(repeats)])
    fallback = (
        panel.recency / panel.median_gap.median()
        if panel.median_gap.notna().any()
        else panel.recency
    )
    scores = {
        "Monetary": panel.monetary,
        "Frequency": panel.frequency,
        "Recency": -panel.recency,
        "RFM": panel.score,
        "Cadence": -panel.overdue.fillna(fallback),
    }
    rows = []
    for goal, truth, sign in [("Value", value, -1), ("Inactive", inactive, 1)]:
        orders = {
            k: np.argsort(sign * v.to_numpy(), kind="stable")[None, :]
            for k, v in scores.items()
        }
        for strategy, order in dict(Random=random, **orders).items():
            for capacity in (10, 20, 30):
                k = n * capacity // 100
                if k == 0:
                    continue
                idx = order[:, :k]
                hits = truth[idx].sum(axis=1).mean()
                revenue = sales[idx].sum(axis=1).mean()
                recall = hits / truth.sum() if truth.any() else np.nan
                outcomes = {}
                for col in ["bought30", "bought60", "visits"]:
                    outcomes[col] = panel[col].to_numpy()[idx].mean()
                for name, col in [
                    ("spend", "spend_change"),
                    ("visit", "frequency_change"),
                ]:
                    changes = panel[col].to_numpy()[idx]
                    valid = np.isfinite(changes)
                    outcomes[name + "_base"] = valid.sum(axis=1).mean()
                    outcomes[name + "_drop"] = (
                        (changes[valid] <= -0.30).mean() if valid.any() else np.nan
                    )
                rows.append(
                    dict(
                        goal=goal,
                        strategy=strategy,
                        capacity=capacity,
                        eligible=n,
                        selected=k,
                        positives=truth.sum(),
                        precision=hits / k,
                        recall=recall,
                        lift=recall * n / k,
                        capture=revenue / sales.sum() if sales.sum() else np.nan,
                        per_selected=revenue / k,
                        inactivity=inactive[idx].mean(),
                        **outcomes,
                    )
                )
    return pd.DataFrame(rows)
