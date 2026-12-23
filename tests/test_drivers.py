"""Controlled reporting periods and publication checks."""

import json
from pathlib import Path
import pandas as pd
import numpy as np
import pytest
from src.revenue_decomposition import paths, periods
from src.publication import decisions, replace_block


def test_paths():
    start = dict(households=2, frequency=3, ticket=5)
    end = dict(households=4, frequency=4, ticket=6)
    bridge = paths(start, end)
    assert len(bridge) == 6
    np.testing.assert_allclose(bridge.sum(axis=1), 66)
    np.testing.assert_allclose(bridge.mean(), -paths(end, start).mean())
    assert paths(start, dict(start, ticket=6)).mean().ticket == 6
    for invalid in (0, np.nan):
        with pytest.raises(ValueError):
            paths(start, dict(end, households=invalid))


def test_reporting_fixture():
    sample = pd.DataFrame(dict(home=[1, 1, 2], dt=[1, 2, 3], cents=[200, 300, 700]))
    p = periods(sample, pd.Series([1, 1, 2]), 2)
    assert p.iloc[0].ticket == 2.5 and pd.isna(p.iloc[1].growth)
    values = {
        r["metric"]: r["value"]
        for r in json.loads(Path("reports/metrics.json").read_text())
    }
    text = "intro<!-- metrics:start -->old<!-- metrics:end -->footer"
    for amount in [200, 500]:
        sample.loc[0, "cents"] = amount
        values["sales"] = periods(sample, pd.Series([1, 1, 2]), 2).sales.sum()
        output = replace_block(text, "metrics", decisions(values))
        assert f"${(amount+1000)/100:.2f}" in output
        assert output.startswith("intro") and output.endswith("footer")
    with pytest.raises(ValueError):
        replace_block("unmarked", "metrics", "new")


def test_manifest_fields():
    items = json.loads(Path("reports/metrics.json").read_text())
    assert len(items) == len({r["metric_id"] for r in items})
    for item in items:
        assert (
            item["unit"] and item["source_python"] and Path(item["source_sql"]).exists()
        )
        assert isinstance(item["value"], (float, int))
