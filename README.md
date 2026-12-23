# Retail Analytics: Customer Retention & Promotion Strategy

**[Open the interactive Tableau dashboard ↗](https://public.tableau.com/views/Retail_Analytics_17979172058300/SalesOverview?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes)** · [Download the workbook](tableau/Retail_Analytics.twbx) · [View the SQL](sql) · [Executive brief](reports/executive_summary.md)

**DuckDB SQL · Python · Tableau · Parquet** · Where should a grocery retailer spend its next retention and merchandising budget?

The 2017 panel covers **2,469 households**, **155,848 baskets**, **1,469,307 purchase lines** and **20,940,529 promotion records**. Retailer revenue totaled **$4,596,039.58**.

- **Separate value from inactivity.** At 20% capacity, past spend captured **50.63%** of revenue over the next 90 days. The longest-absent fifth had **23.11%** inactivity. [Backtest](reports/targeting.md) · [Calculation](notebooks/08_targeting_backtest.ipynb)
- **Rebuild audiences before launch.** **51.74%** of qualified assignments had a different 90-day pre-campaign label than at year end. [Campaign audit](reports/campaign_targeting.md) · [Calculation](notebooks/07_promotion_analysis.ipynb)
- **Pilot displays selectively.** The matched difference was **+0.078 units per selling week**. High-volume items influence the estimate. [Robustness checks](reports/promotion_robustness.md) · [Calculation](notebooks/07_promotion_analysis.ipynb)

[![Open Sales Overview in Tableau to explore monthly revenue, categories, brands and loyalty pricing](tableau/screenshots/SalesOverview.png)](https://public.tableau.com/views/Retail_Analytics_17979172058300/SalesOverview?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes)

## Explore the Analysis

Start with **08** for the CRM decision or **04** for the sales reconciliation. Each notebook includes executed Python, intermediate tables and a check against the underlying data.

| Notebook | Business question | Method and implementation | Finding |
|---|---|---|---|
| [01 · Data](notebooks/01_data_understanding.ipynb) | What counts as a trip? | [Key and grain checks](sql/01_quality.sql) | 1.47M lines map to 155,848 baskets. |
| [02 · Cleaning](notebooks/02_data_cleaning.ipynb) | What would an inner join lose? | [Join audits](src/data_validation.py) | Unmapped lines retain $172.57 of sales. |
| [03 · Exploration](notebooks/03_exploratory_data_analysis.ipynb) | How concentrated is demand? | [Cumulative shares](sql/03_sales.sql) | 1,031 households account for 80% of sales. |
| [04 · Sales](notebooks/04_sales_performance.ipynb) | Why did May outperform April? | [Basket aggregation and mix](sql/03_sales.sql) | More daily trips offset lower spend per trip. |
| [05 · RFM](notebooks/05_customer_segmentation.ipynb) | Does At Risk mean unlikely to return? | [Tie-aware scoring](src/rfm.py) | 172 of 177 returned in Q4. |
| [06 · Retention](notebooks/06_retention_analysis.ipynb) | Who was still shopping in December? | [Cohort denominators](sql/05_retention.sql) | 88.5% of January’s cohort was active. |
| [07 · Promotions](notebooks/07_promotion_analysis.ipynb) | Does display space warrant a trial? | [Campaign snapshots](sql/09_campaign_snapshots.sql) · [Clustered inference](src/robustness.py) | Matched difference +0.078 units per selling week. |
| [08 · Targeting](notebooks/08_targeting_backtest.ipynb) | Whom should CRM contact first? | [Historical features](sql/10_cadence.sql) · [Ranking](src/targeting.py) | The top spend list captured 50.63% of future sales. |

## How the Results Were Derived

[Prepare](src/prepare_data.py) converts pinned R files to Parquet. [DuckDB](sql/02_model.sql) preserves transaction lines and constructs baskets. The notebooks reconstruct key calculations before comparing them with production outputs. Follow the [metric lineage](docs/metric_lineage.md) from each decision to its denominator, window and [computed values](reports/metrics.json).

## Interactive Tableau Dashboards

Click a preview to open its live dashboard. Select a mark to filter related charts, then click it again to clear the selection.

**Core views** · [Sales Overview](https://public.tableau.com/views/Retail_Analytics_17979172058300/SalesOverview?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes) · [Customer Insights](https://public.tableau.com/views/Retail_Analytics_17979172058300/CustomerInsights?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes) · [Promotion Performance](https://public.tableau.com/views/Retail_Analytics_17979172058300/PromotionPerformance?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes)

**Decision studies** · [Targeting](https://public.tableau.com/views/Retail_Analytics_17979172058300/Targeting?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes) · [Campaign Audiences](https://public.tableau.com/views/Retail_Analytics_17979172058300/CampaignAudiences?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes) · [Display Study](https://public.tableau.com/views/Retail_Analytics_17979172058300/DisplayStudy?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes)

[Interaction guide and metric definitions](tableau/README.md)

## Key Business Findings

| Decision | Evidence | Follow-up |
|---|---|---|
| Review the assortment | 15.91% of sold products generated 80% of revenue. The household equivalent was 41.76%. | Check availability on high-volume items before removing the long tail. |
| Evaluate coupon targeting | Campaign 18 had 214 redeeming households out of 1,133 assigned. | Compare offer variants within the same eligible audience. |
| Examine discount exposure | Private label generated 28.25% of revenue. Loyalty deals covered 66.15% of private-label sales versus 44.63% for national brands. | Test price sensitivity within comparable categories. |

## Business Problem

Operations needs demand context, CRM needs a way to prioritize households, and marketing and category managers need to know which promotions merit a controlled trial.

## Dataset Overview

The Complete Journey panel includes purchases at 457 observed stores and 68,509 purchased product IDs. Six related tables describe products, households, assignments, campaign windows, coupon eligibility and redemption. [Provenance and checksums](data/README.md)

## Tools & Technologies

DuckDB handles joins, date windows, ranking, cohort grids and scoring. Python uses pyreadr and PyArrow for ingestion, pandas, NumPy and SciPy for summaries and inference and the Hyper API for Tableau extracts. The [offline Plotly report](dashboard/retail_dashboard.html) is available separately.

## Data Architecture

RDS/RDA → compressed Parquet → DuckDB facts and dimensions → aggregate tables → reports and dashboard.

```mermaid
erDiagram
    DIM_HOUSEHOLD ||--o{ FACT_TRANSACTIONS : shops
    DIM_PRODUCT o|--o{ FACT_TRANSACTIONS : classifies
    DIM_STORE ||--o{ FACT_TRANSACTIONS : records
    DIM_DATE ||--o{ FACT_TRANSACTIONS : dates
    DIM_PRODUCT ||--o{ FACT_PROMOTIONS : features
    DIM_STORE ||--o{ FACT_PROMOTIONS : hosts
    DIM_HOUSEHOLD ||--o{ BRIDGE_HOUSEHOLD_CAMPAIGN : receives
    DIM_CAMPAIGN ||--o{ BRIDGE_HOUSEHOLD_CAMPAIGN : targets
    DIM_CAMPAIGN ||--o{ BRIDGE_COUPON_PRODUCT : offers
    DIM_PRODUCT o|--o{ BRIDGE_COUPON_PRODUCT : qualifies
    BRIDGE_HOUSEHOLD_CAMPAIGN ||--o{ FACT_COUPON_REDEMPTIONS : validates
```

[Model SQL](sql/02_model.sql) · [Grain, keys and metric definitions](docs/methodology.md)

## Data Cleaning & Quality

Basket IDs map to a single household, store and timestamp. Left joins preserve $172.57 across 4,836 unmapped lines. Conflicting placements remain unknown. The pipeline validates source and joined revenue to the cent. [Checks](sql/01_quality.sql) · [Quality report](docs/data_quality_report.md)

## Sales Performance Analysis

Average basket value was $29.49. Grocery contributed 50.40% of sales. Store 367 led the panel at $148,169.67. May led fully covered months at $401,629.29. December lacks Dec 25 observations. Gasoline dominates the Coupon/Misc category and is excluded from measured item counts.

[Sales SQL](sql/03_sales.sql) · [Category growth](sql/08_diagnostics.sql) · [Sales tables](reports/sales.md)

## Customer Segmentation

Seven mutually exclusive RFM segments cover all purchasing households. The 549 year-end Champions differ from the 590 scored in September. The Q4 validation retains all 2,446 households observed by September, including 141 with no later purchase.

[Scoring SQL](sql/04_customers.sql) · [Profiles and validation](reports/customers.md)

[![Open Customer Insights in Tableau to compare RFM segments, Q4 purchasing and cohort retention](tableau/screenshots/CustomerInsights.png)](https://public.tableau.com/views/Retail_Analytics_17979172058300/CustomerInsights?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes)

### Targeting

Compare six strategies at the September 30 cutoff. At 20% capacity, select Monetary to inspect the value list and its separately ranked inactivity counterpart. [Full backtest across dates and capacities](reports/targeting.md)

[![Open Targeting in Tableau](tableau/screenshots/Targeting.png)](https://public.tableau.com/views/Retail_Analytics_17979172058300/Targeting?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes)

## Customer Retention

Of 1,983 households first observed in January, 88.5% shopped in December. This measures activity in that month and allows gaps between visits. [Cohort SQL](sql/05_retention.sql) · [Heatmap with cohort sizes](dashboard/retention.png)

## Promotion Performance

Among campaigns contained within 2017, 371 of 1,490 distinct Type A participants redeemed at least once. Campaign audiences overlap. Only 22.2% of transaction lines had an unambiguous placement match. The paired study compares two known conditions within product and store.

[Campaign SQL](sql/06_campaigns.sql) · [Placement SQL](sql/07_promotions.sql) · [Campaign tables](reports/campaigns.md)

[![Open Promotion Performance in Tableau to filter campaign reach and redemption rates by type](tableau/screenshots/PromotionPerformance.png)](https://public.tableau.com/views/Retail_Analytics_17979172058300/PromotionPerformance?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes)

### Campaign Audiences

Select Champions to see 405 redemptions at the household–campaign level across 2,393 assignments. Labels use the 90 days before launch. [Compare all history windows](reports/campaign_targeting.md)

[![Open Campaign Audiences in Tableau](tableau/screenshots/CampaignAudiences.png)](https://public.tableau.com/views/Retail_Analytics_17979172058300/CampaignAudiences?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes)

### Display Study

Select Matched to compare the 95% interval, point estimate, pair count and clustered standard error. The nine models use different weights or samples. [Methods and coverage](reports/promotion_robustness.md)

[![Open Display Study in Tableau](tableau/screenshots/DisplayStudy.png)](https://public.tableau.com/views/Retail_Analytics_17979172058300/DisplayStudy?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes)

## Business Recommendations

Start with [randomized reminders and a store display pilot](reports/experiment_design.md). Review [break-even requirements](reports/promotion_economics.md) before allocating funds. The [decision register](reports/business_recommendations.md) defines target groups, metrics, risks and guardrails.

## Limitations

Households can include multiple people. Panel participation limits generalization. Initial observation does not establish acquisition. Campaign selection, missing inventory and costs prevent causal lift, profit and ROI estimates.

## Repository Structure

- [SQL](sql) contains ordered models and analyses. [Python](src) runs the pipeline.
- [Notebooks](notebooks) explore quality, sales, households and promotions.
- [Reports](reports) and [dashboard](dashboard) contain aggregate outputs. [Tests](tests) enforce reconciliation and publication checks.

## How to Reproduce

Use Python 3.12 and Make from the repository root. The full promotion RDS is decoded in memory before DuckDB runs with a 3 GB working limit. Allow additional memory for Python and temporary storage.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
make all
make test
```

Run from the repository root. After the initial build, `make notebooks` executes the authored notebooks in fresh kernels without saving changes. Use `make refresh-notebooks` to update saved outputs after editing. Review aggregate outputs before committing.

The first run downloads pinned files. Verified files are reused. Local CSVs live under data/exports. Run `make screenshots` with Google Chrome installed to refresh the offline Plotly previews. The README images are high-resolution renders of the published Tableau views. Run `make advanced` after preparation to refresh SQL, backtests, scenarios and sensitivity analyses. CI runs artificial panels and publication checks. See the [audit](docs/analytical_audit.md) and [results manifest](reports/metrics.json). Full integration tests require the local database.

## Data Sources

[Complete Journey](https://bradleyboehmke.github.io/completejourney/) · [Business dictionary](https://bradleyboehmke.github.io/completejourney/articles/completejourney.html) · [Transactions](https://bradleyboehmke.github.io/completejourney/reference/get_transactions.html) · [Promotions](https://bradleyboehmke.github.io/completejourney/reference/get_promotions.html) · [Upstream repository](https://github.com/bradleyboehmke/completejourney)
