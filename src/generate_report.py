from pathlib import Path
import duckdb, numpy as np, pandas as pd
from scipy.stats import t

db = duckdb.connect(
    "data/local.duckdb", read_only=True, config={"threads": 4, "memory_limit": "3GB"}
)


def df(sql):
    return db.sql(sql).df()


from .formatting import table

x = df("from matched order by product_id,store_id")
delta = x.combined - x.baseline
# Two-way cluster sandwich for an intercept-only model, one row per intersection.
u = delta - delta.mean()


def meat(key):
    g = u.groupby(key).sum()
    return (g @ g) * len(g) / (len(g) - 1)


se = np.sqrt(meat(x.product_id) + meat(x.store_id) - u.var() * len(x)) / len(x)
dof = min(x.store_id.nunique(), x.product_id.nunique()) - 1
critical = t.ppf(0.975, dof)
lo, hi = delta.mean() + np.array([-1, 1]) * critical * se
result = f"""# Adding a special display to a mailer

Across {len(x):,} product–store pairs ({x.product_id.nunique():,} products, {x.store_id.nunique()} stores, {x.n_weeks.sum():,} selling weeks), mean measured units per selling week were **{x.baseline.mean():.3f}** with mailer alone and **{x.combined.mean():.3f}** with both. Paired difference **{delta.mean():+.3f} units** (95% CI {lo:.3f} to {hi:.3f}, SE {se:.4f}, two-sided p = {2*t.sf(abs(delta.mean()/se),dof):.4g}).

Would display space merit a trial? H0 is zero mean within-pair difference. H1 is a nonzero difference. Average each condition within the same product and store, then weight pairs equally. Week 1 is truncated. Week 53 has six recorded days. Only weeks with a sale and measured quantity qualify. Pooling weeks handles repeated pair observations. The intercept sandwich adds product and store cluster variances and subtracts their intersection, using {dof} degrees of freedom. Common calendar shocks and households shopping across stores may still correlate errors. Prices, holiday timing, exposure selection and inventory can confound this comparison. Test before allocating space.
"""
print(result.splitlines()[2])
Path("reports/display_study.md").write_text(result)
quality = [
    "# Data quality and field inventory",
    "Source columns appear with their Parquet types and null counts. Excess rows compare the full tuple with distinct records.",
]
for f in sorted(Path("data/processed").glob("*.parquet")):
    name = f.stem
    schema = df(f"describe {name}")
    fields = schema.column_name.tolist()
    n, distinct, *nulls = db.execute(
        f"select count(*),count(distinct s),"
        + ",".join(f"count(*)-count({c})" for c in fields)
        + f" from {name} s"
    ).fetchall()[0]
    quality.extend(
        [
            f"## {name} · {n:,} rows · {n-distinct:,} excess",
            table(schema[["column_name", "column_type"]].assign(missing=nulls)),
        ]
    )
for title, query in {
    "Line diagnostics": "from checks",
    "Discount ranges": "select min(retail_disc) retail_min,max(retail_disc) retail_max,min(coupon_disc) coupon_min,max(coupon_disc) coupon_max,min(coupon_match_disc) match_min,max(coupon_match_disc) match_max from transactions",
    "Product, household and placement joins": """select 'Source' stage,count(*) n,sum(sales_value::decimal(14,2)) revenue,1 matched from transactions
union all select 'Product',count(*),sum(rev),count(brand)/count(*) from fact_transactions
union all select 'RFM',count(*),sum(rev),count(segment)/count(*) from observed
union all select 'Unique placement',count(*),sum(rev),countif(records=1)/count(*) from observed""",
    "Placement records per transaction": "select records,count(*) n,sum(rev) revenue from observed group by 1",
    "Campaign window": "select complete,count(distinct campaign_id) campaigns,count(*) assignments,sum(events) events from assignments group by 1",
    "Promotion coverage": "select min(week) first_week,max(week) last_week,count(distinct store_id) stores,count(distinct week) n_weeks from promotions",
    "Scoring bands": "select score,min_days,max_days,min_trips,max_trips,min_sales,max_sales from thresholds join (select fs score,min(f) min_trips,max(f) max_trips from rfm group by 1) using(score) join (select ms score,min(m) min_sales,max(m) max_sales from rfm group by 1) using(score) order by 1",
}.items():
    quality.extend(["## " + title, table(df(query))])
quality.append(
    """Remove 4,872 repeated coupon mappings at the bridge. All 6,589 assignments survive campaign and household joins. All 2,102 redemption rows match assignment, coupon pool and campaign dates. Keep repeated events because no event ID distinguishes repeats. Sixteen coupon mappings lack product metadata. Preserve these for pool checks. Demographics cover 801 of 2,469 purchasing households. Leave other attributes missing.

Basket signatures agree with distinct IDs. Keep zero prices and 8,869 zero quantities ($12.52) for reconciliation. No negative quantities. Twenty sub-cent values are floating residuals. Round revenue to cents. Flag 3,507 coupon excesses and avoid interpreting line cash estimates as receipts. Retain high values including $840 lines. Exclude gasoline and missing product types from measured quantities (21,007 lines) because gasoline reaches 89,638 raw units. Retain all revenue including 4,836 unmapped lines ($172.57). Unclassified includes missing categories.

12,785 placement keys have two distinct records. Treat conflicts as unknown. Null records mean no lookup hit. December 25 has no recorded trips. Cause unknown. Suppress growth across incomplete periods."""
)
Path("docs/data_quality_report.md").write_text("\n\n".join(quality))
for file, names in {
    "customers": ["profiles", "validation", "activity", "retention"],
    "campaigns": ["performance", "by_type", "by_segment", "exposure", "discounts"],
    "sales": [
        "kpi",
        "monthly",
        "weekly",
        "brands",
        "departments",
        "categories",
        "top_products",
        "stores",
        "pairs",
        "basket_stats",
        "growth",
    ],
}.items():
    Path(f"reports/{file}.md").write_text(
        "# "
        + file.title()
        + " | 2017\n\nDollar amounts are USD. Selected rankings show up to 20 rows.\n\n"
        + {
            "customers": "Profiles use year-end labels. Validation scores September 30 for October–December. Cohorts start at first observed purchase.",
            "campaigns": "Segment labels use December history for description only. [Pre-launch comparison](campaign_targeting.md). Complete indicates calendar containment.",
            "sales": "Growth compares May with April in the category table. December change versus November is a raw dollar difference with December 25 missing. Basket quantiles are P10 / P50 / P90 / P99.",
        }[file]
        + "\n\n"
        + "\n\n".join(
            "## "
            + ("KPIs" if name == "kpi" else name.replace("_", " ").title())
            + "\n\n"
            + table(
                df(
                    "from "
                    + name
                    + (
                        " limit 20"
                        if name in ["categories", "pairs", "stores", "growth"]
                        else ""
                    )
                )
            )
            for name in names
        )
    )

with Path("reports/campaigns.md").open("a") as report:
    report.write(
        "\n\n## Observed sales by year-end segment and placement\n\n"
        + table(df("from exposure_segment order by segment,sales desc"))
    )
    report.write(
        "\n\n## Leading categories by placement\n\nTop ten categories by total revenue. Units exclude gasoline and missing types.\n\n"
        + table(
            df(
                "from exposure_category semi join (select category from categories order by sales desc limit 10) using(category) order by category,sales desc"
            )
        )
    )
    report.write(
        "\n\n## Loyalty reliance in the ten largest categories\n\n"
        + table(
            df(
                "select category,sales,discount_share from categories order by sales desc limit 10"
            )
        )
    )
