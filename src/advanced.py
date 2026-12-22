from pathlib import Path
import duckdb
import pandas as pd
import matplotlib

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
(out / "campaign_targeting.md").write_text(f"""# Who could CRM identify before launch?

Annual RFM uses purchases through December. For complete 2017 campaigns, **{windows.iloc[1].reclassified:.1%}** of qualified 90-day assignments change label versus that annual description. Rebuild the list on launch day before any purchases. Changes reflect both timing and window length.

{table(windows)}

Each row pools household–campaign assignments. A household can appear across campaigns. Rate counts assignments with at least one in-window pool-valid redemption divided by all assignments. Eligible rate restricts both sides to qualified assignments. Qualification requires 60 calendar days available since January 1 and two distinct shopping days in the window ending yesterday. Shorter histories stay visible. Available uses all prior panel days. Ranks use everyone observed within each window before selection. Coverage measures calendar span, not continuous enrollment.

## 90-day history by launch segment

{table(detail)}

Annual Champions counts the same assignments classified as Champions at year end. Compare within campaign before choosing an audience. Targeting and offer mix confound pooled rates. [Campaign detail](campaign_segments.csv) includes partial campaigns flagged complete=false, observed days and events per redeemer. Type A product mappings cannot identify coupons delivered.
""")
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

{table(final[final.capacity==20].drop(columns=['capacity','cutoff']))}

[All cutoffs and capacities](strategies.csv) · [Cumulative gains](figures/gains.png) · [Lift](figures/lift.png) · [Capacity sensitivity](figures/capacity.png)

March 31 and June 30 are historical checks. September 30 is the final evaluation, already explored in the original project. Each includes all households observed since January through cutoff. No rule is fitted. Outcome windows do not overlap, but households recur. Historical checks at 20% follow.

{table(results[(results.capacity==20)&(results.cutoff!='2017-09-30')][['cutoff','goal','strategy','selected','precision','lift','capture']])}

Value positives are the top fifth by next 90-day revenue. Inactive positives have no basket in those days. Rank high spending, many baskets, short recency, high summed RFM or low overdue ratio for value. Reverse each for inactivity. Break ties by ascending household ID, floor capacities and average 200 random permutations (seed 435 per snapshot). Precision divides hits by selected, recall by positives, lift divides precision by prevalence. Capture divides selected sales by all eligible future sales.

Cadence divides recency by median gap over distinct purchase dates. Multiple same-day baskets still count toward frequency. Below three gaps use the snapshot median of household median gaps as fallback. Keep irregular shoppers (gap SD above mean) flagged. The local history table also tracks changes in sales and visits over successive 30-day periods. These diagnostics do not drive the rankings. Predictive concentration cannot establish incremental response.
""")
