"""Artificial panels. No fixture contributes to published results."""

from pathlib import Path
import duckdb
import pandas as pd
from src.targeting import compare


def test_future_and_sparse():
    d = duckdb.connect()
    d.execute(
        """create table baskets as select 1 household_id, date '2017-09-30'-i::int dt,10 revenue from range(4) t(i);
 insert into baskets values (1,'2017-09-30',10);
 create table dim_campaign as select 3 campaign_id,date '2017-10-01' start_date;
 create table bridge_household_campaign as select 3 campaign_id,i household_id from range(1,3) t(i);
 create table assignments as select *,true complete,'A' campaign_type,'Other' segment,NULL::int events from dim_campaign join bridge_household_campaign using(campaign_id)"""
    )
    d.execute(
        Path("sql/04_customers.sql").read_text().split("create or replace table rfm")[0]
    )

    def snapshot():
        for i in ("09", "10"):
            d.execute(next(Path("sql").glob(i + "*.sql")).read_text())
        return [
            d.sql("from " + s + " order by all").fetchall()
            for s in ("campaign_features", "customer_history")
        ]

    before = snapshot()
    assert d.sql(
        "select bought30,bought60,bought90,median_gap,frequency from backtest"
    ).fetchall()[0] == (False, False, False, 1, 5)
    assert d.sql(
        "select count(*) from campaign_features where pre_segment='Insufficient history'"
    ).fetchall()[0] == (3,)
    d.execute("insert into baskets values (1,'2017-10-01',800),(2,'2017-11-01',999)")
    assert snapshot() == before
    assert d.sql("select count(*),sum(future_sales) from backtest").fetchall()[0] == (
        1,
        800,
    )


def test_capacity_ties_capture():
    x = pd.DataFrame(
        dict(
            household_id=range(20),
            future_sales=list(range(20)),
            bought90=[False] + [True] * 19,
            recency=2,
            median_gap=1,
            monetary=1,
            frequency=1,
            score=1,
            overdue=2,
            visits=1,
            bought30=False,
            bought60=False,
            spend_change=-0.5,
            frequency_change=0,
        )
    )
    a = compare(x)
    pd.testing.assert_frame_equal(a, compare(x.iloc[::-1]))
    assert (a.selected == a.capacity // 5).all()
    assert a.query("strategy=='Monetary' and capacity==20").capture.eq(6 / 190).all()
