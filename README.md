# Retail Analytics: Customer Retention & Promotion Strategy

**[Open the interactive Tableau dashboard ↗](https://public.tableau.com/views/Retail_Analytics_17979172058300/SalesOverview?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes)** · [Download the workbook](tableau/Retail_Analytics.twbx) · [View the SQL](sql) · [Executive brief](reports/executive_summary.md) · [Python](src) · [Notebooks](notebooks) · [Lineage](docs/metric_lineage.md) · [Methods](docs/analytical_methodology.md)

## Executive Summary

Where should a grocery retailer spend its next retention and merchandising budget?

<!-- metrics:start -->
The 2017 panel covers **2,469 households**, **155,848 baskets**, **1,469,307 purchase lines** and **20,940,529 promotion records**. Retailer revenue totaled **$4,596,039.58**.

## Key Business Decisions

- **Separate service from reactivation.** At 20% capacity, past spend captured **50.63%** of 90-day revenue versus 46.56% for RFM. The longest-absent fifth had 23.11% inactivity. [Backtest](notebooks/08_retention_and_targeting.ipynb)
- **Freeze audiences before launch.** 51.74% of qualified assignments changed labels between launch and year end. [Campaign audit](reports/campaign_targeting.md)
- **Test displays before expanding.** The matched difference was +0.078 units per selling week. [Inference](notebooks/09_promotion_performance.ipynb)
<!-- metrics:end -->

[![Open Sales Overview in Tableau to explore monthly revenue, categories, brands and loyalty pricing](tableau/screenshots/SalesOverview.png)](https://public.tableau.com/views/Retail_Analytics_17979172058300/SalesOverview?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes)

## Interactive Tableau Dashboards

Click a preview to open its live dashboard. Select a mark to filter related charts, then click it again to clear the selection.

**Core views** · [Sales Overview](https://public.tableau.com/views/Retail_Analytics_17979172058300/SalesOverview?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes) · [Customer Insights](https://public.tableau.com/views/Retail_Analytics_17979172058300/CustomerInsights?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes) · [Promotion Performance](https://public.tableau.com/views/Retail_Analytics_17979172058300/PromotionPerformance?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes)

**Decision studies** · [Targeting](https://public.tableau.com/views/Retail_Analytics_17979172058300/Targeting?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes) · [Campaign Audiences](https://public.tableau.com/views/Retail_Analytics_17979172058300/CampaignAudiences?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes) · [Display Study](https://public.tableau.com/views/Retail_Analytics_17979172058300/DisplayStudy?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes)

[Interaction guide and metric definitions](tableau/README.md)

## Explore the Analysis

| Notebook | Business question | Analytical method | Finding | Code |
|---|---|---|---|---|
| [01 Audit](notebooks/01_business_understanding_and_data_audit.ipynb) | What is a trip? | Key signatures | Multiple lines share a checkout | [Source](sql/01_quality.sql) |
| [02 Cleaning](notebooks/02_data_cleaning_and_quality.ipynb) | What would an inner join lose? | Anti-join | Unmapped lines carry revenue | [Source](src/data_validation.py) |
| [03 Model](notebooks/03_data_modeling_and_validation.ipynb) | Where can counts inflate? | Cardinality tests | Offers map to multiple products | [Source](sql/02_model.sql) |
| [04 Exploration](notebooks/04_exploratory_data_analysis.ipynb) | Does brand mix matter? | Conditional shares | Private labels have higher deal exposure | [Source](sql/03_sales.sql) |
| [05 Drivers](notebooks/05_sales_performance_and_revenue_drivers.ipynb) | Why did May grow? | Shapley bridge | Frequency contributed most | [Source](src/revenue_decomposition.py) |
| [06 Products](notebooks/06_product_and_market_basket_analysis.ipynb) | Which pairing deserves a pilot? | Support and lift | Pasta and sauce clear the reach floor | [Source](sql/03_sales.sql) |
| [07 Segments](notebooks/07_customer_segmentation.ipynb) | Are labels stable? | Tied ranks and sensitivity | Recent history shifts membership | [Source](src/rfm.py) |
| [08 Targeting](notebooks/08_retention_and_targeting.ipynb) | Whom should CRM prioritize? | Paired backtest | Spend beat RFM for revenue capture | [Source](src/targeting.py) |
| [09 Promotions](notebooks/09_promotion_performance.ipynb) | Do displays warrant testing? | Two-way clustered intervals | Volume restrictions attenuate the contrast | [Source](src/robustness.py) |
| [10 Decisions](notebooks/10_business_decisions_and_experiments.ipynb) | Which pilots fit? | Power and break-even | CRM needs broader recruitment | [Source](src/scenario_analysis.py) |

## Business Questions

[Management priorities](docs/business_problem.md) span demand, assortment, retention, campaign eligibility and display space.

## KPI Framework

[Revenue tree](docs/kpi_framework.md) · [Metric dictionary](docs/metric_dictionary.md) · [Calculated components](reports/metrics.json)

## Data Architecture

```mermaid
flowchart LR
 R[Complete Journey R files] --> P[Parquet]
 P --> D[DuckDB facts and dimensions]
 D --> A[SQL aggregates and Python studies]
 A --> M[Metric manifest and reports]
 A --> T[Tableau extracts]
 P --> N[Notebook checks]
 D --> N
```

## Analytical Findings

<!-- findings:start -->
- [May versus April](notebooks/05_sales_performance_and_revenue_drivers.ipynb) · Household reach contributed $12,904.22, frequency $15,971.83 and ticket $-501.20. Annual basket value averaged $29.49.
- [Concentration](notebooks/06_product_and_market_basket_analysis.ipynb) · 15.91% of sold IDs and 41.76% of households accounted for 80% of sales in their respective rankings.
- [Pricing](notebooks/04_exploratory_data_analysis.ipynb) · Private label generated 28.25% of sales. Deal exposure was 66.15% versus 44.63% for national brands.
<!-- findings:end -->

## Statistical Validation

[Placement robustness](reports/promotion_robustness.md) compares nine specifications. [Targeting](notebooks/08_retention_and_targeting.ipynb) resamples the same households for both frozen lists. Neither design identifies incremental response.

<details>
<summary>Open five more interactive dashboard previews</summary>

[![Open Customer Insights in Tableau to compare RFM segments, Q4 purchasing and cohort retention](tableau/screenshots/CustomerInsights.png)](https://public.tableau.com/views/Retail_Analytics_17979172058300/CustomerInsights?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes)

[![Open Targeting in Tableau](tableau/screenshots/Targeting.png)](https://public.tableau.com/views/Retail_Analytics_17979172058300/Targeting?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes)

[![Open Promotion Performance in Tableau to filter campaign reach and redemption rates by type](tableau/screenshots/PromotionPerformance.png)](https://public.tableau.com/views/Retail_Analytics_17979172058300/PromotionPerformance?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes)

[![Open Campaign Audiences in Tableau](tableau/screenshots/CampaignAudiences.png)](https://public.tableau.com/views/Retail_Analytics_17979172058300/CampaignAudiences?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes)

[![Open Display Study in Tableau](tableau/screenshots/DisplayStudy.png)](https://public.tableau.com/views/Retail_Analytics_17979172058300/DisplayStudy?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes)

</details>

## Business Recommendations

Start with [randomized reminders and a store display pilot](reports/experiment_design.md). Review [break-even requirements](reports/promotion_economics.md) before allocating funds. The [decision register](reports/business_recommendations.md) defines target groups, metrics, risks and guardrails.

## Limitations

Households can include multiple people. Panel participation limits generalization. Initial observation does not establish acquisition. Campaign selection, missing inventory and costs prevent causal lift, profit and ROI estimates.

## Reproduce the Project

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

## References

[Methodological references](docs/analytical_methodology.md) · [Reconciliation and audit](docs/refactoring_audit.md)
