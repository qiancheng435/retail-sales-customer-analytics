# From a decision to its denominator

Read [the generated manifest](../reports/metrics.json) for unrounded values, source datasets, formulas and observation periods. [Lineage checks](../src/lineage.py) recompute ratios from components and stop the build on disagreement. Monetary values use retailer dollars. The panel runs from January through December 2017. A missing date means observation is uncertain.

| Published claim | Calculation and grain | Reproduce |
|---|---|---|
| Sales and scale | Count transaction and placement rows separately. Sum sales rounded to cents once. Divide by validated distinct baskets for ABV. Count purchasing household IDs separately. | [Grain](../notebooks/01_business_understanding_and_data_audit.ipynb) · [Sales](../notebooks/05_sales_performance_and_revenue_drivers.ipynb) · [SQL](../sql/03_sales.sql) |
| Missing products | Keep all lines in a left join. Sum revenue on unmatched product keys before any category filter. | [Cleaning](../notebooks/02_data_cleaning_and_quality.ipynb) · [Model](../sql/02_model.sql) |
| Assortment and brands | Rank sold IDs by descending sales. Include the first crossing of 80%. Divide deal dollars by brand sales, and brand dollars by all sales. Store and department rankings use the same retained lines. | [Mix](../notebooks/04_exploratory_data_analysis.ipynb) · [Rankings](../sql/03_sales.sql) |
| Segment value and Q4 | Score once at each cutoff. Divide distinct Q4 buyers by all September members of that segment. Annual counts use December history. | [RFM](../notebooks/07_customer_segmentation.ipynb) · [SQL](../sql/04_customers.sql) |
| January cohort | December active among January first-observed households divided by the original January base. Intervening gaps are allowed. | [Retention](../notebooks/08_retention_and_targeting.ipynb) · [SQL](../sql/05_retention.sql) |
| Campaign 18 and Type A | Distinct in-window redeeming households divided by distinct assigned households at the requested level. Type-level reach deduplicates across campaigns. | [Campaign SQL](../sql/06_campaigns.sql) · [Marketing](../notebooks/09_promotion_performance.ipynb) |
| Launch labels | Count changed labels among qualified 90-day assignments in calendar-contained campaigns. One household can contribute to several launches. Champion response counts assignments with a redemption, independent of event count. | [Snapshot SQL](../sql/09_campaign_snapshots.sql) · [Comparison](../reports/campaign_targeting.md) |
| Display evidence | Keep measured selling weeks with unique placement. Average both arms within each switching product and store. Average paired differences equally. Cluster by product and store. | [Exposure](../sql/07_promotions.sql) · [Inference](../notebooks/09_promotion_performance.ipynb) · [Sensitivity](../src/robustness.py) |
| Value and inactivity | Freeze September 30 features. Floor 20% of eligible households. For spend ranking divide selected sales by eligible sales. For longest absence divide selected nonbuyers by selected households. Both outcomes end December 29. | [Backtest](../notebooks/08_retention_and_targeting.ipynb) · [Rules](../src/targeting.py) |

## What changes on rebuild?

- Source checksums and expected counts identify the pinned release. Regression expectations in tests detect drift.
- Lookbacks, tie rules and targeting capacities define the analysis. Scenario inputs are [editable assumptions](../config/scenario_assumptions.yml).
- Observed results come from data. The manifest stores null components for counts and statistical estimates without a single ratio. For model-specific samples and intervals use [specifications](../reports/specifications.csv).
- Marked README and executive brief blocks refresh from the manifest. Other editorial passages and published Tableau views are curated snapshots. Review them against refreshed outputs before publishing a different panel. Only the generated [offline dashboard](../dashboard/retail_dashboard.html) carries a Linguist generated-file attribute. Its Python source and notebook code remain visible.

## Additional checks

- The [model notebook](../notebooks/03_data_modeling_and_validation.ipynb) compares pre-join and post-join dollars before downstream analysis.
- The [monthly bridge](../src/revenue_decomposition.py) consumes checkout totals. Each of the three May contributions in the manifest is a mean across six paths. [Notebook 05](../notebooks/05_sales_performance_and_revenue_drivers.ipynb) enumerates the paths independently.
- [Notebook 06](../notebooks/06_product_and_market_basket_analysis.ipynb) verifies the exact crossing item and directional association measures against SQL 03.
- The [publication module](../src/publication.py) writes only marked sections. The manifest tracks observed metrics. Planning assumptions and trial sizing remain separate in [Notebook 10](../notebooks/10_business_decisions_and_experiments.ipynb).
