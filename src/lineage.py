"""Reconcile published ratios to aggregate components without exporting IDs."""

import math


def enrich(db, metrics):
    """Attach provenance to existing metrics and include operational denominators."""

    def rows(sql):
        return db.execute(sql).fetchall()

    def annotate(item, section, datasets, formula, num=None, den=None):
        if den is not None and not math.isclose(
            num / den, item["value"], abs_tol=1e-10
        ):
            raise ValueError(item["metric"])
        item.update(
            notebook_section=section,
            source_datasets=datasets.split(),
            formula=formula,
            numerator=num,
            denominator=den,
        )

    def add(name, value, source, definition, *args, period="2017"):
        item = dict(
            metric=name,
            value=value,
            source=source,
            period=period,
            definition=definition,
        )
        annotate(item, *args)
        metrics.append(item)

    panel = db.sql(
        "from backtest where cutoff=date '2017-09-30' order by household_id"
    ).df()
    ranks = dict(
        Monetary=panel.monetary,
        RFM=panel.score,
        Recency=panel.recency,
        Cadence=panel.overdue.fillna(panel.recency / panel.median_gap.median()),
    )
    campaigns = (
        "transactions campaigns campaign_descriptions coupons coupon_redemptions"
    )
    placement = "transactions products promotions"
    sales = "05 · Build the denominator once"
    for item in metrics:
        name = item["metric"]
        if name in ("sales", "trips", "households"):
            annotate(
                item,
                sales,
                "transactions",
                dict(
                    sales="sum(round(sales_value,2))",
                    trips="count(distinct basket_id)",
                    households="count(distinct household_id)",
                )[name],
            )
        elif "_" in name:
            goal, rule, _ = name.split("_")
            value = goal == "Value"
            order = ranks[rule].sort_values(
                ascending=rule == "RFM" and not value, kind="stable"
            )
            chosen = panel.loc[order.index[: len(panel) // 5]]
            parts = (
                (
                    round(float(chosen.future_sales.sum()), 2),
                    round(float(panel.future_sales.sum()), 2),
                )
                if value
                else (int((~chosen.bought90).sum()), len(chosen))
            )
            annotate(
                item,
                "08 · Compare like with like",
                "transactions",
                (
                    "selected revenue / eligible revenue"
                    if value
                    else "selected nonbuyers / selected"
                ),
                *parts,
            )
        elif name == "reclassification":
            parts = rows(
                "select sum(changed),sum(qualified) from campaign_windows where complete and lookback='90d'"
            )[0]
            annotate(
                item,
                "09 · Could we have identified these households?",
                campaigns,
                "changed / qualified assignments",
                *parts,
            )
        else:
            formula = {
                "Matched": "mean of within-pair differences",
                "Raw": "difference of pooled selling-week means",
            }.get(
                name,
                "display coefficient after pair and week demeaning under named restriction",
            )
            annotate(item, "09 · Selling weeks and sensitivity", placement, formula)
    revenue, trips = rows("select sales,trips from kpi")[0]
    add(
        "abv",
        float(revenue) / trips,
        "sql/03_sales.sql",
        "Dollars per basket",
        sales,
        "transactions",
        "revenue / trips",
        float(revenue),
        trips,
    )
    for kind, n, total in rows(
        "select kind,countif(cumulative<0.8)+1,count(*) from pareto group by kind order by kind"
    ):
        add(
            kind + "_80",
            n / total,
            "sql/03_sales.sql",
            "Minimum share accounting for 80% of sales",
            "06 · Concentration",
            "transactions",
            "first crossing rank / sold population",
            n,
            total,
        )
    for brand, total, deals in rows(
        "select brand,sum(rev),sum(rev) filter(deal) from fact_transactions where brand is not null group by brand order by brand"
    ):
        for key, num, den in [("sales", total, revenue), ("deal", deals, total)]:
            add(
                brand + "_" + key,
                float(num / den),
                "sql/03_sales.sql",
                "Revenue share within panel or loyalty share within brand",
                "04 · Revenue mix",
                "transactions products",
                key + " sales / applicable sales",
                float(num),
                float(den),
            )
    for segment, n in rows("select segment,households from profiles order by segment"):
        add(
            "annual_" + segment,
            n,
            "sql/04_customers.sql",
            "December household count",
            "07 · Assign one label per household",
            "transactions",
            "count by segment",
        )
    for segment, n, total in rows(
        "select segment,buyers,eligible from validation order by segment"
    ):
        add(
            "Q4_" + segment,
            n / total,
            "sql/04_customers.sql",
            "Return among September households",
            "07 · How many came back?",
            "transactions",
            "buyers / eligible",
            n,
            total,
            period="2017-10-01 to 2017-12-31",
        )
    for campaign, n, total, start, end in rows(
        "select campaign_id,redeemers,reach,start_date,end_date from performance order by campaign_id"
    ):
        add(
            f"campaign_{campaign}",
            n / total,
            "sql/06_campaigns.sql",
            "Assigned households redeeming in observed campaign dates",
            "09 · Can every event be attributed?",
            campaigns,
            "distinct redeemers / reach",
            n,
            total,
            period=f"{start} to {end} intersect 2017",
        )
    for key, sql, source, section, datasets, definition in [
        (
            "jan_dec",
            "select round(rate*base),base from retention where cohort=1 and age_months=11",
            "05_retention",
            "08 · Build a constant denominator",
            "transactions",
            "December active / January first observed",
        ),
        (
            "type_a",
            "select redeemers,reach from by_type where complete and campaign_type='Type A'",
            "06_campaigns",
            "09 · Can every event be attributed?",
            campaigns,
            "distinct Type A redeemers / distinct Type A reach in complete campaigns",
        ),
        (
            "launch_champions",
            "select sum(redeemers),sum(assigned) from campaign_segments where complete and lookback='90d' and pre_segment='Champions'",
            "09_campaign_snapshots",
            "09 · Could we have identified these households?",
            campaigns,
            "redeeming Champion assignments / Champion assignments at launch",
        ),
        (
            "placement_coverage",
            "select countif(records=1),count(*) from observed",
            "07_promotions",
            "09 · Selling weeks",
            placement,
            "unique placement matches / lines",
        ),
    ]:
        n, total = map(int, rows(sql)[0])
        add(
            key,
            n / total,
            "sql/" + source + ".sql",
            definition,
            section,
            datasets,
            definition,
            n,
            total,
        )
    from .revenue_decomposition import periods, paths

    baskets = db.sql(
        "select dt, household_id as home, revenue*100 as cents from baskets"
    ).df()
    month = baskets.dt.dt.to_period("M")
    panel = periods(baskets, month, month.sort_values().unique().days_in_month)
    bridge = paths(panel.loc["2017-04"], panel.loc["2017-05"]).mean()
    for factor, dollars in bridge.items():
        add(
            "may_" + factor,
            float(dollars),
            "sql/02_model.sql",
            "April to May accounting contribution in USD",
            "05 · Which component accounts for May growth?",
            "transactions",
            "mean marginal change across six orders",
            period="2017-04 to 2017-05",
        )
    for table in ["transactions", "promotions"]:
        add(
            table + "_rows",
            rows("select count(*) from " + table)[0][0],
            "sql/01_quality.sql",
            "Source row count",
            "01 · Inventory",
            table,
            "count(*)",
        )
    for item in metrics:
        key = item["metric"]
        unit = "fraction"
        if key.startswith("annual_") or key == "households":
            unit = "households"
        elif key in ("sales", "abv") or key.startswith("may_"):
            unit = "USD"
        elif key == "trips":
            unit = "baskets"
        elif key.endswith("_rows"):
            unit = "rows"
        elif "robustness" in item["source"]:
            unit = "units per selling week"
        python = "src.lineage.enrich"
        if key.startswith("may_"):
            python = "src.revenue_decomposition.paths"
        elif "src." in item["source"]:
            python = item["source"].split("→ ")[-1]
        item.update(
            metric_id=key,
            name=key.replace("_", " ").strip().capitalize(),
            unit=unit,
            source_sql=item["source"].split()[0],
            source_python=python,
        )
    return metrics
