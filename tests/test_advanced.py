import json
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
from src.scenario_analysis import calculate
from src.robustness import overlap, within


def test_scenario():
    assert calculate(100, 1, 0.1, 2, 0.5, 10, 5) == dict(
        cost=125, hurdle=250, trips=25, rate=0.25
    )
    assert calculate(100, 0, 0.8, 0, 0.4, 5, 1)["trips"] == 1


@pytest.mark.parametrize(
    "index,value", [(0, 0), (1, -1), (2, 1.2), (3, -2), (4, 0), (5, 0), (6, np.inf)]
)
def test_bad_inputs(index, value):
    args = [100, 1, 0.1, 2, 0.5, 10, 5]
    args[index] = value
    with pytest.raises(ValueError):
        calculate(*args)


def test_artificial_pair_panel():
    x = pd.DataFrame(
        dict(pair=[0, 0, 1, 1, 2, 2], week=[1, 2] * 3, display=[0, 1, 1, 0, 0, 0])
    )
    assert len(overlap(x)) == 4 and overlap(x, 2).empty
    y = 3 * x.pair + 7 * x.week + 0.15 * x.display
    z = within(np.column_stack([x.display, y]), [x.pair, x.week - 1])
    assert np.linalg.lstsq(z[:, :1], z[:, 1], rcond=None)[0][0] == pytest.approx(0.15)


def test_publication():
    metrics = {
        r["metric"]: r["value"]
        for r in json.loads(Path("reports/metrics.json").read_text())
    }
    for name in ["README.md", "reports/executive_summary.md"]:
        text = Path(name).read_text()
        for key in [
            "Value_Monetary_capture",
            "Inactive_Recency_precision",
            "reclassification",
        ]:
            assert f"{metrics[key]:.2%}" in text
    s = pd.read_csv("reports/specifications.csv").set_index("model")
    assert (s.lower < s.estimate).all() and (s.upper > s.estimate).all()
    assert s.loc["Matched", "estimate"] == pytest.approx(metrics["Matched"])
    assert f"{metrics['Matched']:+.3f}" in Path("reports/display_study.md").read_text()


@pytest.mark.skipif(not Path("data/local.duckdb").exists(), reason="Requires full data")
def test_full_snapshots():
    import duckdb

    d = duckdb.connect("data/local.duckdb", read_only=True)
    for sql in [
        "select count(*)=3*count(distinct(campaign_id,household_id)) and bool_and(last_seen is null or last_seen<start_date) from campaign_features",
        "select count(*)=3*(select count(*) from assignments) from campaign_features",
        "select bool_and(w.assigned=p.reach and w.redeemers=p.redeemers and w.rate=p.rate and w.qualified<=w.assigned) from campaign_windows w join performance p using(campaign_id)",
        "select bool_and(bought30<=bought60 and bought60<=bought90) and count(bought30)=count(*) and count(*)=count(distinct(cutoff,household_id)) from backtest",
        "select bool_and(n=(select count(distinct household_id) from baskets where dt<=a.cutoff)) from (select cutoff,count(*) n from backtest group by cutoff) a",
    ]:
        assert d.sql(sql).fetchall() == [(True,)], sql
    s = pd.read_csv("reports/specifications.csv").set_index("model")
    pairs, cells, beta = d.sql(
        "select count(*),sum(n_weeks),avg(combined-baseline) from matched"
    ).fetchall()[0]
    assert (pairs, cells) == tuple(s.loc["Matched", ["pairs", "cells"]])
    assert beta == pytest.approx(s.loc["Matched", "estimate"])
    c = pd.read_csv("reports/coverage.csv")
    lines, known, sales = d.sql(
        "select count(*),countif(records=1),sum(rev) from observed"
    ).fetchall()[0]
    for _, g in c.groupby("dimension"):
        assert (g.lines.sum(), g.known_lines.sum()) == (lines, known)
        assert g.revenue.sum() == pytest.approx(float(sales))
