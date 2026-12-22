"""Illustrative planning parameters only. The input is the JSON subset of YAML."""

import math, json
from pathlib import Path


def calculate(households, contact, redemption, retailer_coupon, margin, basket, fixed):
    if (
        type(households) != int
        or households <= 0
        or not 0 < margin <= 1
        or not 0 <= redemption <= 1
        or basket <= 0
        or not all(
            type(v) in (int, float) and math.isfinite(v) and v >= 0
            for v in (contact, redemption, retailer_coupon, margin, basket, fixed)
        )
    ):
        raise ValueError("Check population, probabilities, unit economics and costs")
    cost = fixed + households * (contact + redemption * retailer_coupon)
    hurdle = cost / margin
    trips = math.ceil(round(hurdle / basket, 10))
    return dict(cost=cost, hurdle=hurdle, trips=trips, rate=trips / households)


def generate(out, save):
    from .formatting import table
    import pandas as pd
    import matplotlib.pyplot as plt

    cases = json.loads(Path("config/scenario_assumptions.yml").read_text())
    base = cases["Base"]
    plan = pd.DataFrame([dict(case=k, **calculate(**v)) for k, v in cases.items()])
    grid = pd.DataFrame(
        [
            [
                calculate(**dict(base, margin=m, redemption=r))["rate"]
                for r in [0.05, 0.15, 0.25]
            ]
            for m in [0.2, 0.3, 0.4]
        ]
    )
    fig, ax = plt.subplots(figsize=(6, 3))
    ax.imshow(grid, cmap="Blues", aspect="auto", vmin=0, vmax=grid.max().max() * 1.7)
    for i, row in grid.iterrows():
        for j, v in row.items():
            ax.text(j, i, f"{v:.1%}", ha="center", va="center")
    ax.set(
        xticks=range(3),
        xticklabels=["5%", "15%", "25%"],
        yticks=range(3),
        yticklabels=["20%", "30%", "40%"],
        xlabel="Redemption",
        ylabel="Gross margin",
        title="Required extra trips per contacted household",
    )
    save("sensitivity")
    costs = pd.DataFrame(
        [
            dict(fixed=f, **calculate(**dict(base, fixed=f)))
            for f in (0, base["fixed"], 2 * base["fixed"])
        ]
    )
    (out / "promotion_economics.md").write_text(
        f"""# What would a campaign need to earn?

Illustration only. No historical cost, response lift or realized return enters this model. The audience assumes a larger rollout beyond this panel.

## Assumed inputs in USD

{table(pd.DataFrame(cases).T.reset_index(names='case'))}

Edit [assumptions](../config/scenario_assumptions.yml) using JSON syntax. Contact is per household. Assume one redemption per redeemer. Only the retailer-funded amount enters cost. Set it to zero for fully reimbursed coupons. Basket is incremental revenue before that coupon, after other discounts. Apply gross margin before the separately modeled subsidy.

## Calculated thresholds

{table(plan)}

Cost equals fixed expense plus audience times contact cost and expected subsidy per contact. Revenue hurdle equals cost divided by margin. Trips round the hurdle divided by basket revenue up to whole transactions. Rate is trips per contact, equivalent to required incremental purchase probability only with one extra trip per converting household. Above 100% that model is infeasible. Higher redemption raises subsidy at fixed response. Require experimental evidence that extra contribution covers costs before expansion.

![Base cost assumptions](figures/sensitivity.png)

## Fixed expense sensitivity at base terms

{table(costs)}
"""
    )
