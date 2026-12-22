# Retail Analytics in Tableau

[Open the live Tableau dashboard](https://public.tableau.com/views/Retail_Analytics_17979172058300/SalesOverview?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes)

[Download the packaged workbook](Retail_Analytics.twbx) and open it in Tableau. Each page contains four worksheets. Select a mark to filter related charts and clear the selection to restore the full view. Header figures stay fixed as you filter.

| Page | Try this selection | Scope |
|---|---|---|
| [Sales Overview](https://public.tableau.com/views/Retail_Analytics_17979172058300/SalesOverview?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes) | Select Private in Brand mix | Monthly sales, loyalty pricing and category revenue. Top ten membership stays fixed at the annual level. |
| [Customer Insights](https://public.tableau.com/views/Retail_Analytics_17979172058300/CustomerInsights?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes) | Select Champions | Compare December profiles with the same segment label scored independently in September. Cohorts remain independent. |
| [Promotion Performance](https://public.tableau.com/views/Retail_Analytics_17979172058300/PromotionPerformance?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes) | Select Type A | Compare campaign reach and redemption rates within the 19 calendar-contained campaigns. Selling-week placement averages remain independent. |
| [Targeting](https://public.tableau.com/views/Retail_Analytics_17979172058300/Targeting?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes) | Select Monetary | September 30, 20% capacity and two separate rankings. The value list captures 50.63% of future sales. The inactivity list prioritizes low historical spend. |
| [Campaign Audiences](https://public.tableau.com/views/Retail_Analytics_17979172058300/CampaignAudiences?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes) | Select Champions | Complete campaigns, 90-day launch labels, 405 of 2,393 assignments redeemed. Insufficient history has no label-change denominator. |
| [Display Study](https://public.tableau.com/views/Retail_Analytics_17979172058300/DisplayStudy?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes) | Select Matched | 10,950 pairs, +0.0783 units per selling week and interval limits of 0.0449 and 0.1116. |

## Data contract

Eight embedded Hyper extracts contain 648 aggregate rows. Sales uses month, category group, brand and loyalty pricing. Customer uses one row per segment. Offers uses one row per campaign. Placement uses one row per recorded condition including unknowns. Cohorts uses first observed month and elapsed month. No household or basket identifiers are included.

The Q4 percentage divides later buyers by September-eligible households in that group. Redemption percentages divide unique redeemers by assigned households per campaign. Do not sum percentages or campaign audiences across campaigns. Placement comparisons condition on sales and cannot identify causal lift.

Targeting joins the two objectives by rule in [strategies](../reports/strategies.csv). The horizon ends December 29. Frequency and spend rank in opposite directions for the two objectives. The random benchmark averages 200 draws. The [campaign extract](../reports/campaign_segments.csv) pools household–campaign assignments by pre-launch label. Response uses all assignments. Label changes use qualified assignments only. The [study extract](../reports/specifications.csv) uses one row per model with product and store clustered intervals. Neither targeting performance nor display associations measure incremental response.

## Rebuild

After the [main build](../README.md#how-to-reproduce), run these commands from the project root with the virtual environment active.

```sh
python -m pip install tableauhyperapi==0.0.27579
make advanced
python -m src.tableau
python -m pytest tests/test_tableau.py
```

The [builder](../src/tableau.py) reads local DuckDB tables, checks total revenue, writes temporary extracts and packages the dashboard definitions and extracts together.


## Public view checks

The published view opens with all brands included. The tab bar shows only the six dashboards. After republishing, check **Settings → Show Sheets** on Tableau Public and verify navigation in a signed-out browser. Use the direct links above for independent access. All 24 supporting worksheets are hidden in the package and can be unhidden for editing.

- Select Private and check that loyalty and regular revenue round to $859,059 and $439,512. Clear the selection to restore all brands.
- Select Champions and check that both segment comparisons narrow to Champions while the cohort matrix remains visible. Clear to restore seven groups.
- Select Type A and check that both campaign charts show #08, #13, #18 and #27. Clear to restore all 19 campaigns.

## Reading the charts

- Read the sales line from January to December. Hover to see the monthly amount. The category remainder keeps revenue reconcilable.
- Read the cohort matrix across each row. Blank future months have no opportunity to return.
- On the two campaign scatterplots, each point represents one campaign or one pre-launch segment. Hover for its identity. Reach and assignment counts are on the vertical axis.
- In the display study, each horizontal interval begins at the lower confidence limit. Its width equals the upper limit minus the lower limit. The raw interval spans zero. Compare estimates on the same sample before interpreting changes.

Layout references include Israel Ayoola’s [Superstore Sales Dashboard](https://public.tableau.com/app/profile/israel.ayo/viz/SuperstoreSalesDashboard_17403964185480/KPIsSummary) and Ananya D’s [Superstore Sales and Orders](https://public.tableau.com/app/profile/ananya.dikshit/viz/SuperstoreSalesandOrdersDashboard-TheBarChartWay/Dashboard2).
