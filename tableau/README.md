# Retail Analytics in Tableau

[Download the packaged workbook](Retail_Analytics.twbx) and open it in Tableau. Each page contains four worksheets. Select a mark to filter related charts and clear the selection to restore the full view. Headers give fixed annual context.

| Page | Try this selection | Scope |
|---|---|---|
| Sales Overview | Select Private in Brand class | Monthly sales, loyalty pricing and category revenue. Top ten membership stays fixed at the annual level. |
| Customer Insights | Select Champions | Compare December profiles with the same segment label scored independently in September. Cohorts remain independent. |
| Promotion Performance | Select Type A | Compare campaign reach and redemption rates within the 19 calendar-contained campaigns. Selling-week placement averages remain independent. |

## Data contract

Five embedded Hyper extracts contain 625 aggregate rows. Sales uses month, category group, brand and loyalty pricing. Customer uses one row per segment. Offers uses one row per campaign. Placement uses one row per recorded condition including unknowns. Cohorts uses first observed month and elapsed month. No household or basket identifiers are included.

The Q4 percentage divides later buyers by September-eligible households in that group. Redemption percentages divide unique redeemers by assigned households per campaign. Do not sum percentages or campaign audiences across campaigns. Placement comparisons condition on sales and cannot identify causal lift.

## Rebuild

After the [main build](../README.md#how-to-reproduce), run these commands from the project root with the virtual environment active.

```sh
python -m pip install tableauhyperapi==0.0.27579
python -m src.tableau
python -m pytest tests/test_tableau.py
```

The [builder](../src/tableau.py) reads local DuckDB tables, checks total revenue, writes temporary extracts and packages the dashboard definitions and extracts together.
