"""Selling-week sensitivity analysis with product and store clustering."""

import numpy as np
import pandas as pd


def overlap(x, minimum=1):
    """Keep pairs with at least minimum selling weeks in each arm."""
    counts = x.groupby(["pair", "display"]).week.transform("size")
    both = x.groupby("pair").display.transform("nunique") == 2
    return x[both & (counts.groupby(x.pair).transform("min") >= minimum)]


def within(z, groups):
    """Remove crossed group means from a numeric design by alternating projections."""
    z = z.copy()
    for _ in range(500):
        old = z.copy()
        for group in groups:
            n = np.bincount(group)
            for col in z.T:
                col -= (np.bincount(group, col) / n)[group]
        if abs(z - old).max() < 1e-9:
            return z
    raise ValueError("Fixed effects did not converge")


def estimate(x, name, method="fe", controls=False):
    """Return the display contrast and product/store clustered uncertainty for selling cells."""
    from scipy.stats import t

    cells = len(x)
    weeks = x.week.nunique()
    if method == "paired":
        diff = x.groupby(["product_id", "store_id", "display"]).qty.mean().unstack()
        y = (diff[1] - diff[0]).to_numpy()
        x = diff.reset_index()
        x["pair"] = range(len(x))
        beta = y.mean()
        influence = (y - beta) / len(y)
    else:
        cols = ["qty", "display"] + (["price", "discount"] if controls else [])
        z = x[cols].to_numpy(dtype=float)
        if method == "fe":
            z = within(z, [pd.factorize(x[k])[0] for k in ("pair", "week")])
        else:
            z -= z.mean(axis=0)
        y, X = z[:, 0], z[:, 1:]
        b = np.linalg.lstsq(X, y, rcond=None)[0]
        beta = b[0]
        influence = (y - X @ b) * (X @ np.linalg.inv(X.T @ X)[:, 0])

    def meat(key):
        sums = np.bincount(pd.factorize(x[key])[0], influence)
        return sums @ sums * len(sums) / (len(sums) - 1)

    se = np.sqrt(meat("product_id") + meat("store_id") - meat("pair"))
    stores = x.store_id.nunique()
    half = t.ppf(0.975, min(stores, x.product_id.nunique()) - 1) * se
    return dict(
        model=name,
        cells=cells,
        pairs=x.pair.nunique(),
        stores=stores,
        weeks=weeks,
        estimate=beta,
        se=se,
        lower=beta - half,
        upper=beta + half,
    )


def run(query, out, save):
    from .formatting import table
    import matplotlib.pyplot as plt

    x = query(
        """select product_id,store_id,week,(exposure_group='Display + Mailer')::int display,
 sum(units) qty,sum(rev)/nullif(sum(units),0) price,avg(deal::int) discount
 from observed where week>1 and units is not null and exposure_group in ('Display + Mailer','Mailer Only')
 group by all order by 1,2,3"""
    )
    x["pair"] = x.groupby(["product_id", "store_id"]).ngroup()
    both = overlap(x)
    pos = overlap(both[both.qty > 0])
    totals = x.groupby("product_id").qty.sum()
    keep = totals[totals <= totals.quantile(0.99)].index
    results = pd.DataFrame(
        [
            estimate(x, "Raw", "raw"),
            estimate(both, "Matched", "paired"),
            estimate(both, "Pair + week FE"),
            estimate(pos, "Positive FE"),
            estimate(pos, "Price + deal FE", controls=True),
            estimate(overlap(both, 2), "Two each FE"),
            estimate(overlap(both[both.week < 53]), "Full weeks FE"),
            estimate(overlap(both[both.week < 47]), "Before W47 FE"),
            estimate(both[both.product_id.isin(keep)], "Trim volume FE"),
        ]
    )
    results.to_csv(out / "specifications.csv", index=False)
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.errorbar(
        results.estimate,
        results.model,
        xerr=results.upper - results.estimate,
        fmt="o",
        color="#007670",
    )
    ax.axvline(0, color="gray", ls=":")
    ax.invert_yaxis()
    ax.set(
        title="Display plus mailer vs mailer alone · 2017",
        xlabel="Units per selling week (95% intervals, distinct samples and weights)",
    )
    save("promotion_coefficient_plot")
    coverage = pd.concat(
        [
            query(
                f"""select '{label}' dimension,({col})::varchar bucket,count(*) lines,sum(rev) revenue,
 count(*) filter(records=1) known_lines,sum(if(records=1,rev,0)) known_sales,
 known_lines/lines coverage,known_sales/nullif(revenue,0) revenue_share
 from observed group by 1,2 order by 2"""
            )
            for label, col in [
                ("Store", "store_id"),
                ("Category", "category"),
                ("Month", "strftime(dt,'%Y-%m')"),
            ]
        ]
    )
    coverage.to_csv(out / "coverage.csv", index=False)
    m = coverage[coverage.dimension == "Month"]
    fig, ax = plt.subplots(figsize=(8, 3))
    ax.plot(range(1, 13), 100 * m.coverage, "o-", label="Lines")
    ax.plot(range(1, 13), 100 * m.revenue_share, "s--", label="Revenue")
    ax.set(
        xticks=range(1, 13),
        xlabel="Month in 2017",
        ylabel="Unique placement match (%)",
        title="How much of the panel has usable placement records?",
    )
    ax.legend()
    save("promotion_coverage")
    (out / "promotion_robustness.md").write_text(
        f"""# Does the display comparison survive calendar controls?

![Selling weeks](figures/promotion_coefficient_plot.png)

{table(results)}

SE and limits refer to units per selling week. [Full precision](specifications.csv). Raw weights each measured selling cell once, including stores and products without overlap. Matched gives equal weight to each product–store with both conditions. FE uses one row per selling cell among switchers, removing pair and week means iteratively. Identification depends on residual display variation. These answer different questions.

Weeks 2–53 exclude the opening day. Full weeks also removes week 53 (check the date audit for gaps). Before W47 excludes the late holiday period. Two each requires two weeks per condition. Trim removes products above the 99th percentile of measured volume in the raw comparison. Each restriction retains both exposures per pair. Compare positive-unit FE with price + deal on identical cells. Realized revenue per unit and share of loyalty deal lines may reflect the intervention and purchase mix. Adjusting for them is exploratory.

Two-way cluster variance adds product and store score sums of squares and subtracts pair intersections, each scaled by G/(G−1). Intervals use t with the smaller cluster count minus one. Week effects absorb common levels, leaving possible time dependence, cross-store shoppers and heterogeneous holiday demand. Restricted samples can be especially imprecise. No correction for multiple exploratory specifications.

## Coverage precedes extrapolation

![Placement coverage](figures/promotion_coverage.png)

Unique placement covers {m.known_lines.sum()/m.lines.sum():.1%} of lines and {m.known_sales.sum()/m.revenue.sum():.1%} of revenue across all transactions. [Store, category and month](coverage.csv) include unknowns in totals. Conflicts and missing matches never enter either arm. Coverage does not establish inventory or unsold opportunities. Use the estimates to motivate a store trial only.
"""
    )
    return results
