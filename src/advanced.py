from pathlib import Path
import duckdb
import pandas as pd
import matplotlib


def main() -> None:
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from .targeting import compare
    from .formatting import table

    out = Path("reports")
    db = duckdb.connect("data/local.duckdb", read_only=True)

    def query(q):
        return db.sql(q).df()

    def save(name):
        plt.tight_layout()
        plt.savefig(out / "figures" / f"{name}.png", dpi=180, bbox_inches="tight")
        plt.close()

    windows = query(
        """select lookback,sum(assigned) assigned,sum(qualified) qualified,sum(changed) changed,
 sum(changed)/sum(qualified) reclassified,sum(redeemers) redeemers,sum(redeemers)/sum(assigned) rate,
 sum(qualified*eligible_rate)/sum(qualified) eligible_rate
 from campaign_windows where complete group by all order by 1"""
    )
    detail = query(
        """select pre_segment,count(*) assigned,count(events) filter(events>0) redeemers,redeemers/assigned rate,
 countif(segment='Champions') annual_champions
 from campaign_features join assignments using(campaign_id,household_id)
 where complete and lookback='90d' group by all order by assigned desc"""
    )
    query("from campaign_segments").to_csv(out / "campaign_segments.csv", index=False)
    (out / "campaign_targeting.md").write_text(
        f"""# Who could CRM identify before launch?

Annual RFM uses purchases through December. For complete 2017 campaigns, **{windows.loc[windows.lookback=='90d','reclassified'].item():.1%}** of qualified 90-day assignments change label versus that annual description. Rebuild the list on launch day before any purchases. Changes reflect both timing and window length.

{table(windows)}

Each row pools household–campaign assignments. A household can appear across campaigns. Rate counts assignments with at least one in-window pool-valid redemption divided by all assignments. Eligible rate restricts both sides to qualified assignments. Qualification requires 60 calendar days available since January 1 and two distinct shopping days in the window ending yesterday. Shorter histories stay visible. Available uses all prior panel days. Ranks use everyone observed within each window before selection. Coverage measures calendar span, not continuous enrollment.

## 90-day history by launch segment

{table(detail)}

Annual Champions counts the same assignments classified as Champions at year end. Compare within campaign before choosing an audience. Targeting and offer mix confound pooled rates. [Campaign detail](campaign_segments.csv) includes partial campaigns flagged complete=false, observed days and events per redeemer. Type A product mappings cannot identify coupons delivered.
"""
    )
    x = query("from backtest")
    results = pd.concat(
        [compare(g).assign(cutoff=str(c.date())) for c, g in x.groupby("cutoff")]
    )
    results.to_csv(out / "strategies.csv", index=False)
    final = results[results.cutoff == "2017-09-30"]
    profiles = query(
        """select segment,count(*) households,avg(bought30::int) bought30,avg(bought60::int) bought60,
 avg(bought90::int) bought90,avg(future_sales) future_sales,avg(visits) visits,
 count(spend_change) spend_base,avg((spend_change<=-0.30)::int) spend_drop,
 count(frequency_change) visit_base,avg((frequency_change<=-0.30)::int) visit_drop
 from backtest where month(cutoff)=9 group by all order by households desc"""
    )
    risk = profiles[profiles.segment == "At Risk"].iloc[0]
    q4 = query("from validation where segment='At Risk'").iloc[0]
    for metric, title, name in [
        ("recall", "Share of positives reached (%)", "gains"),
        ("lift", "Precision / prevalence (×)", "lift"),
        ("per_selected", "90-day sales per selection ($)", "capacity"),
    ]:
        fig, axes = plt.subplots(1, 2, figsize=(10, 4))
        for ax, (goal, g) in zip(axes, final.groupby("goal")):
            for strategy, s in g.groupby("strategy"):
                ax.plot(
                    s.capacity,
                    s[metric] * (100 if metric == "recall" else 1),
                    marker="o",
                    label=strategy,
                    ls="--" if strategy == "Random" else "-",
                )
            ax.set(
                title=goal + " targeting · Sep 30",
                xlabel="Capacity (%)",
                ylabel=title,
                xticks=[10, 20, 30],
            )
            ax.grid(alpha=0.2)
        axes[1].legend(loc="center left", bbox_to_anchor=(1, 0.5))
        save(name)
    (out / "targeting.md").write_text(f"""# Choose the list to fit the decision

**{q4.buyers:,} of {q4.eligible:,} At Risk households returned in Q4** (October 1–December 31). Through December 29 the return rate was {risk.bought90:.1%}. Among those with positive prior sales, {risk.spend_drop:.1%} spent at least 30% less. RFM identifies historical value and relative recency. Its At Risk label alone gives little reason to assume inactivity or a pronounced drop in engagement.

## September 30 holdout by historical segment

{table(profiles)}

Bought columns are cumulative return rates in days. Future sales and visits are means including zeros over 90 days. Drops compare the next and preceding 90 days using separate positive bases and a 30% decline threshold. Missing December 25 can depress outcomes.

## One in five contact slots

{table(final[final.capacity==20].drop(columns=['capacity','cutoff','visits','bought30','bought60','spend_base','visit_base','spend_drop','visit_drop']))}

## Are inactive candidates also reducing purchases?

{table(final[(final.capacity==20)&(final.goal=='Inactive')][['strategy','bought30','bought60','visits','spend_base','spend_drop','visit_base','visit_drop']])}

Use prior sales for the value list and recency as a simple inactivity screen. Do not substitute absence for declining spend. Random bases average across draws and decline rates pool valid draw selections.

[All cutoffs and capacities](strategies.csv) · [Cumulative gains](figures/gains.png) · [Lift](figures/lift.png) · [Capacity sensitivity](figures/capacity.png)

March 31 and June 30 are historical checks. September 30 is the final evaluation, already explored in the original project. Each includes all households observed since January through cutoff. No rule is fitted. Outcome windows do not overlap, but households recur. Historical checks at 20% follow.

{table(results[(results.capacity==20)&(results.cutoff!='2017-09-30')][['cutoff','goal','strategy','selected','precision','lift','capture']])}

Value positives are the top fifth by next 90-day revenue. Inactive positives have no basket in those days. Rank high spending, many baskets, short recency, high summed RFM or low overdue ratio for value. Reverse each for inactivity. Break ties by ascending household ID, floor capacities and average 200 random permutations (seed 435 per snapshot). Precision divides hits by selected, recall by positives, lift divides precision by prevalence. Capture divides selected sales by all eligible future sales.

Cadence divides recency by median gap over distinct purchase dates. Multiple same-day baskets still count toward frequency. Below three gaps use the snapshot median of household median gaps as fallback. Keep irregular shoppers (gap SD above mean) flagged. The local history table also tracks changes in sales and visits over successive 30-day periods. These diagnostics do not drive the rankings. Predictive concentration cannot establish incremental response.
""")

    from .robustness import run

    specs = run(query, out, save)

    from .scenario_analysis import generate

    generate(out, save)

    import json, math
    from scipy.stats import norm

    def sample(sd, effect, tests):
        return math.ceil(
            2 * ((norm.ppf(1 - 0.025 / tests) + norm.ppf(0.8)) * sd / effect) ** 2
        )

    pool = (
        x[x.cutoff == x.cutoff.max()]
        .sort_values(["recency", "household_id"], ascending=[False, True])
        .head(len(x[x.cutoff == x.cutoff.max()]) // 5)
    )
    p = pool.bought30.mean()
    stores = query("""select store_id,avg(qty) avg_units from (
 select store_id,product_id,week,sum(units) qty from observed
 where exposure_group='Mailer Only' and units is not null and week between 2 and 52 group by all
 ) group by 1""")
    sd = stores.avg_units.std()
    a = sample(math.sqrt(p * (1 - p)), 0.05, 2)
    b = sample(sd, 0.1, 1)
    (out / "experiment_design.md").write_text(f"""# Field test protocols

Planning only. Freeze assignment before outreach. Use 80% power, two-sided 5% family error and equal allocation. Approximate independent units per arm as twice the squared product of outcome SD and the sum of critical and power z scores divided by squared MDE. Re-estimate variance with a clean pre-period before enrollment. No interim efficacy looks.

## A · Can reminders recover trips without a subsidy?

Select consented households in the longest recency fifth at enrollment. Exclude active competing offers before ranking. Within store and historical spend band, seed and log household assignment 1:1:1 to usual communications, a single day-one reminder, or the same reminder with a household-bound $2 retailer coupon expiring day 14. Hypothesize each treatment improves 30-day purchase probability versus usual care. Include all randomized households even without redemption. Estimate risk differences with block controls and robust errors, two Bonferroni-adjusted comparisons at 2.5% each.

The September proxy returned at {p:.2%} in 30 days. An assumed five percentage point gain needs about **{a:,} per arm** using common baseline variance. Only {len(pool):,} candidates exist before consent checks. Expand enrollment across independent markets before testing. Suppress cross-arm contacts and monitor shared accounts. Track trips, revenue, unsubscribes and contribution after subsidy over 60 days. Scale only if the adjusted lower bound exceeds zero, net contribution improves and opt-outs rise by less than 0.5 points. A direct comparison of active arms would need separate power.

## B · Does a special display justify scarce space?

Recruit stores with common assortment, verified inventory and identical mailer schedules. Randomize stores within region and baseline volume strata to mailer only or identical mailer plus standardized endcap for eight weeks following eight baseline weeks. Freeze eligible SKUs and store weeks before randomization. Record compliance, stockouts and true zeros using inventory and POS logs. Audit missing feeds separately. Separate neighboring catchments to reduce spillover.

Primary outcome is each store's mean units per scheduled SKU-week. Assume a 0.10 unit MDE. Across {len(stores)} mailer stores the SD of selling-cell means was {sd:.3f} (weeks 2–52). This proxy suggests **{b:,} stores per arm** versus {len(stores)} total observed. {'Insufficient stores.' if 2*b>len(stores) else 'Confirm feasibility with the planned assortment.'} Store averages already aggregate correlated weeks and products. The panel excludes unsold cells and cannot establish final power. Simulate blocked assignments on complete store histories before launch.

Estimate equal-store intention-to-treat differences adjusting for baseline mean and strata, with within-block randomization inference. Test for higher volume and monitor category margin net of space and labor, displaced SKU sales and stockouts. Require a positive lower 95% limit, positive net category contribution and no more than a one-point stockout increase. All thresholds are proposed.
""")

    def metric(goal, strategy, column):
        return float(
            final.loc[
                (final.capacity == 20)
                & (final.goal == goal)
                & (final.strategy == strategy),
                column,
            ].item()
        )

    metrics = []

    def record(name, value, source, period, definition):
        metrics.append(
            dict(
                metric=name,
                value=value,
                source=source,
                period=period,
                definition=definition,
            )
        )

    for col in ["sales", "trips", "households"]:
        record(
            col,
            (
                float(query("from kpi")[col].item())
                if col == "sales"
                else int(query("from kpi")[col].item())
            ),
            "sql/03_sales.sql · kpi",
            "2017-01-01 to 2017-12-31",
            dict(
                sales="Retailer revenue in USD",
                trips="Distinct baskets",
                households="Purchasing households",
            )[col],
        )
    for goal, strategy, column in [
        ("Value", "Monetary", "capture"),
        ("Value", "RFM", "capture"),
        ("Inactive", "Recency", "precision"),
        ("Inactive", "Cadence", "precision"),
        ("Inactive", "RFM", "precision"),
    ]:
        record(
            f"{goal}_{strategy}_{column}",
            metric(goal, strategy, column),
            "sql/10_cadence.sql · backtest → src.targeting.compare",
            "2017-10-01 to 2017-12-29",
            "September 30 top fifth by rule. Capture is share of revenue and precision is share inactive among selected.",
        )
    record(
        "reclassification",
        float(windows.loc[windows.lookback == "90d", "reclassified"].item()),
        "sql/09_campaign_snapshots.sql · campaign_windows",
        "2017 calendar-contained campaigns",
        "Label differs from annual among eligible 90-day assignments",
    )
    for row in specs.itertuples():
        record(
            row.model,
            row.estimate,
            "sql/07_promotions.sql · observed → src.robustness.estimate",
            "2017 weeks 2–" + str(1 + row.weeks),
            "Display plus mailer minus mailer units per selling week. See specifications.csv for sample and interval.",
        )
    from .lineage import enrich

    metrics = enrich(db, metrics)
    (out / "metrics.json").write_text(
        json.dumps(metrics, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
