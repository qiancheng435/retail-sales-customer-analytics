# Retail Sales, Customer Segmentation & Promotion Performance Analytics

**[Open the interactive Tableau dashboard ↗](https://public.tableau.com/views/Retail_Analytics_17979172058300/SalesOverview?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes)** · [Download the workbook](tableau/Retail_Analytics.twbx) · [View the SQL](sql)

## Executive Summary

Where should a grocery retailer invest its next retention and merchandising budget? This analysis follows **2,469 households** through **155,848 baskets**, **1,469,307 purchase lines** and **20,940,529 promotion records** in 2017. Observed retailer revenue totaled **$4,596,039.58**.

- **Protect valuable relationships.** September Champions accounted for 24.1% of eligible households and 51.6% of their Q4 revenue.
- **Reconsider blanket coupons.** 172 of 177 households flagged At Risk returned in Q4. Test reminders before subsidizing a return.
- **Test complementary placement.** Pasta sauce and dry pasta appeared together in 3,528 baskets, 10.89 times the joint frequency expected under independence.
- **Verify the value of display space.** Across 10,950 matched product–store pairs, adding a display to a mailer was associated with 0.078 more units per selling week (95% CI 0.045–0.112).

**DuckDB SQL · Python · Tableau · Parquet · Plotly · Jupyter · pytest**  
[Management brief](reports/executive_summary.md) · [Proposed experiments](reports/business_recommendations.md) · [Statistical analysis](reports/display_study.md)

## Interactive Tableau Dashboards

Click a preview to open its live dashboard. Select a mark to filter related charts, then click it again to clear the selection.

[Sales Overview](https://public.tableau.com/views/Retail_Analytics_17979172058300/SalesOverview?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes) · [Customer Insights](https://public.tableau.com/views/Retail_Analytics_17979172058300/CustomerInsights?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes) · [Promotion Performance](https://public.tableau.com/views/Retail_Analytics_17979172058300/PromotionPerformance?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes) · [Interaction guide](tableau/README.md)

### Sales Overview

[![Open Sales Overview in Tableau to explore monthly revenue, categories, brands and loyalty pricing](tableau/screenshots/SalesOverview.png)](https://public.tableau.com/views/Retail_Analytics_17979172058300/SalesOverview?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes)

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

## Customer Retention

Of 1,983 households first observed in January, 88.5% shopped in December. This measures activity in that month and allows gaps between visits. [Cohort SQL](sql/05_retention.sql) · [Heatmap with cohort sizes](dashboard/retention.png)

## Promotion Performance

Among campaigns contained within 2017, 371 of 1,490 distinct Type A participants redeemed at least once. Campaign audiences overlap. Only 22.2% of transaction lines had an unambiguous placement match. The paired study compares two known conditions within product and store.

[Campaign SQL](sql/06_campaigns.sql) · [Placement SQL](sql/07_promotions.sql) · [Campaign tables](reports/campaigns.md)

[![Open Promotion Performance in Tableau to filter campaign reach and redemption rates by type](tableau/screenshots/PromotionPerformance.png)](https://public.tableau.com/views/Retail_Analytics_17979172058300/PromotionPerformance?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes)

## Business Recommendations

Prioritize a Champion reminder holdout, a pantry adjacency trial and a randomized display test. The [decision register](reports/business_recommendations.md) defines target groups, metrics, risks and guardrails.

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

The first run downloads pinned files. Verified files are reused. Local CSVs live under data/exports. Run `make screenshots` with Google Chrome installed to refresh the offline Plotly previews. The README images are high-resolution renders of the published Tableau views. CI runs publication checks without source data. Full integration tests require the local database.

## Data Sources

[Complete Journey](https://bradleyboehmke.github.io/completejourney/) · [Business dictionary](https://bradleyboehmke.github.io/completejourney/articles/completejourney.html) · [Transactions](https://bradleyboehmke.github.io/completejourney/reference/get_transactions.html) · [Promotions](https://bradleyboehmke.github.io/completejourney/reference/get_promotions.html) · [Upstream repository](https://github.com/bradleyboehmke/completejourney)
