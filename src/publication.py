"""Update only owned Markdown blocks from the computed manifest."""

from pathlib import Path
import json


def replace_block(text, name, content):
    """Preserve surrounding editorial text and fail on missing markers."""
    start, end = [f"<!-- {name}:{tag} -->" for tag in ("start", "end")]
    if (
        text.count(start) != 1
        or text.count(end) != 1
        or text.index(end) < text.index(start)
    ):
        raise ValueError(name)
    return (
        text.split(start)[0]
        + start
        + "\n"
        + content.strip()
        + "\n"
        + end
        + text.split(end)[1]
    )


def decisions(m):
    """Render executive figures from unrounded observed values."""
    return f"""The 2017 panel covers **{m['households']:,} households**, **{m['trips']:,} baskets**, **{m['transactions_rows']:,} purchase lines** and **{m['promotions_rows']:,} promotion records**. Retailer revenue totaled **${m['sales']:,.2f}**.

## Key Business Decisions

- **Separate service from reactivation.** At 20% capacity, past spend captured **{m['Value_Monetary_capture']:.2%}** of 90-day revenue versus {m['Value_RFM_capture']:.2%} for RFM. The longest-absent fifth had {m['Inactive_Recency_precision']:.2%} inactivity. [Backtest](notebooks/08_retention_and_targeting.ipynb)
- **Freeze audiences before launch.** {m['reclassification']:.2%} of qualified assignments changed labels between launch and year end. [Campaign audit](reports/campaign_targeting.md)
- **Test displays before expanding.** The matched difference was {m['Matched']:+.3f} units per selling week. [Inference](notebooks/09_promotion_performance.ipynb)"""


def main():
    rows = json.loads(Path("reports/metrics.json").read_text())
    m = {r["metric"]: r["value"] for r in rows}
    components = {r["metric"]: r for r in rows}
    change = components["reclassification"]
    risk = components["Q4_At Risk"]
    brief = Path("reports/executive_summary.md")
    body = f"""The panel recorded ${m['sales']:,.2f} from {m['households']:,} households. No treatment was randomized.

| Decision | Evidence | Risk and next step |
|---|---|---|
| Prioritize service by spend | At 20% capacity, spend captured {m['Value_Monetary_capture']:.2%} of 90-day sales versus {m['Value_RFM_capture']:.2%} for RFM. | Many shoppers would return anyway. Keep a control group. |
| Screen by absence | {m['Inactive_Recency_precision']:.2%} of the longest-absent fifth went 90 days without shopping versus {m['Inactive_Cadence_precision']:.2%} for cadence. {risk['numerator']} of {risk['denominator']} September At Risk households returned in calendar Q4. | Recruit enough households before testing reminders and coupons. |
| Freeze launch labels | {change['numerator']:,} of {change['denominator']:,} qualified assignments ({change['value']:.2%}) changed labels. | Timing and history length both differ. Randomize within frozen audiences. |
| Pilot displays selectively | The matched gap was {m['Matched']:+.3f} units per selling week. Pair and week controls gave {m['Pair + week FE']:+.3f}, versus {m['Trim volume FE']:+.3f} after trimming high-volume products. | Selling cells omit unsold opportunities. Verify availability and displacement. |
| Review traffic | May frequency accounted for ${m['may_frequency']:,.2f} of the April to May change. | Match weekdays before scheduling labor. |

[Four pilot designs and feasibility](../notebooks/10_business_decisions_and_experiments.ipynb)"""
    brief.write_text(replace_block(brief.read_text(), "brief", body))
    page = Path("README.md")
    text = replace_block(page.read_text(), "metrics", decisions(m))
    findings = f"""- [May versus April](notebooks/05_sales_performance_and_revenue_drivers.ipynb) · Household reach contributed ${m['may_households']:,.2f}, frequency ${m['may_frequency']:,.2f} and ticket ${m['may_ticket']:,.2f}. Annual basket value averaged ${m['abv']:,.2f}.
- [Concentration](notebooks/06_product_and_market_basket_analysis.ipynb) · {m['Products_80']:.2%} of sold IDs and {m['Households_80']:.2%} of households accounted for 80% of sales in their respective rankings.
- [Pricing](notebooks/04_exploratory_data_analysis.ipynb) · Private label generated {m['Private_sales']:.2%} of sales. Deal exposure was {m['Private_deal']:.2%} versus {m['National_deal']:.2%} for national brands."""
    page.write_text(replace_block(text, "findings", findings))


if __name__ == "__main__":
    main()
