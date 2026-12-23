"""Synthetic fixtures and aggregate publication checks. No customer records."""

import json
from pathlib import Path
import duckdb
import pandas as pd
import pytest
from src.rfm import snapshot
from src.robustness import estimate
from src.data_validation import missing_dates


def test_report_reacts_to_input():
    db = duckdb.connect()
    db.execute("""create table dim_date as select d::date day_id from
    generate_series(date '2017-01-01',date '2017-12-31',interval 1 day) x(d)""")
    assert missing_dates(db) == "None"
    db.execute("delete from dim_date where day_id=date '2017-04-19'")
    assert missing_dates(db) == "April 19"


def test_basket_value_and_retention():
    db = duckdb.connect()
    db.execute("""create table fact_transactions as select *,1 units,false deal from
      (values (1,1,date '2017-01-01',2),(1,1,date '2017-01-01',3),
              (2,2,date '2017-01-01',1),(2,3,date '2017-02-01',6))
      t(household_id,basket_id,dt,rev)""")

    def metrics():
        db.execute(
            "create or replace table baskets as"
            + Path("sql/02_model.sql")
            .read_text()
            .split("create or replace table baskets as")[1]
        )
        db.execute(
            Path("sql/03_sales.sql")
            .read_text()
            .split("create or replace table weekly")[0]
        )
        return db.sql("select sales,trips,households,abv from kpi").fetchall()[0]

    assert metrics() == (12, 3, 2, 4)
    db.execute("update fact_transactions set rev=rev+3 where basket_id=3")
    assert metrics() == (15, 3, 2, 5)
    db.execute(Path("sql/05_retention.sql").read_text())
    assert db.sql(
        "select base,rate from retention where cohort=1 and age_months=1"
    ).fetchall() == [(2, 0.5)]


def test_tied_snapshot():
    db = duckdb.connect()
    db.execute(
        """create table baskets as select i household_id,date '2017-09-30'-cast(i%4 as int) dt,
                i%3 revenue from range(25) t(i)"""
    )
    db.execute(
        Path("sql/04_customers.sql").read_text().split("create or replace table rfm")[0]
    )
    expected = (
        db.sql("from segment_at(date '2017-09-30')")
        .df()
        .set_index("household_id")
        .sort_index()
    )
    db.execute("insert into baskets values (1,'2017-10-01',1000)")
    actual = snapshot(db.sql("from baskets").df(), pd.Timestamp("2017-09-30"))
    assert actual.index.is_unique and actual.segment.notna().all()
    for key in ["rs", "fs", "ms", "segment"]:
        assert actual[key].tolist() == expected[key].tolist()


def test_campaign_pool_does_not_multiply_events():
    db = duckdb.connect()
    db.execute(
        """create table dim_campaign as select 1 campaign_id,'A' campaign_type,
        date '2017-02-01' start_date,date '2017-02-28' end_date;
        create table bridge_household_campaign as select 1 campaign_id,i household_id from range(2) t(i);
        create table rfm as select household_id,'Other' segment from bridge_household_campaign;
        create table bridge_coupon_product as select 1 campaign_id,1 coupon_upc,i product_id from range(3) t(i);
        create table fact_coupon_redemptions as select 0 household_id,1 campaign_id,1 coupon_upc,d redemption_date
        from (values(date '2017-02-01'),(date '2017-02-28'),(date '2017-03-01')) x(d)"""
    )
    db.execute(Path("sql/06_campaigns.sql").read_text())
    assert db.sql(
        "select reach,redeemers,redemptions,rate from performance"
    ).fetchall() == [(2, 1, 2, 0.5)]


def test_clustered_contrast():
    cells = pd.DataFrame(
        [(p, s, d, 1, 2 + d * p) for p in range(3) for s in range(3) for d in (0, 1)],
        columns=["product_id", "store_id", "display", "week", "qty"],
    )
    result = estimate(cells, "fixture", "paired")
    assert result["estimate"] == pytest.approx(1)
    # Product score sums are -1/3, 0, 1/3. Store scores vanish.
    assert result["se"] ** 2 == pytest.approx(1 / 3 - 1 / 12)


def test_saved_walkthroughs():
    books = sorted(Path("notebooks").glob("*.ipynb"))
    assert len(books) == 10
    for path in books:
        cells = json.loads(path.read_text())["cells"]
        counts = [c["execution_count"] for c in cells if c["cell_type"] == "code"]
        assert counts == list(range(1, len(counts) + 1))
        outputs = json.dumps([c.get("outputs") for c in cells])
        assert (
            "image/png" in outputs
            and "/Users/" not in outputs
            and "plotly.js" not in outputs
        )


def test_lineage():
    items = json.loads(Path("reports/metrics.json").read_text())
    for item in items:
        assert item["source_datasets"] and item["notebook_section"] and item["formula"]
        if item["denominator"] is not None:
            assert item["value"] == pytest.approx(
                item["numerator"] / item["denominator"]
            )
    lookup = {item["metric"]: item["value"] for item in items}
    for key in [
        "Products_80",
        "Households_80",
        "Private_sales",
        "Private_deal",
        "National_deal",
    ]:
        assert f"{lookup[key]:.2%}" in Path("README.md").read_text()
