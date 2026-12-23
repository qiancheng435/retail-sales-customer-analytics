# Metric contracts

Use the [manifest](../reports/metrics.json) for exact components and source functions and the [trace table](metric_lineage.md) for runnable notebooks. Unless specified, the window is calendar 2017 in local retail time. Count only observed records. Keep zeros, leave unknown dimensions unassigned and suppress undefined ratios. SQL numbers identify files in [sql](../sql). Notebook numbers identify independently executed Python calculations in [notebooks](../notebooks).

| Decision and metric | Numerator / denominator and grain | Source, joins and eligibility | Limit and implementation |
|---|---|---|---|
| Trading scale · sales | Sum line sales rounded to cents, USD | Transactions left to product ID, including unknowns | No second discount deduction. SQL 02–03, Python 02 and 05 |
| Reach · H | Distinct purchasing households per period | Transaction household IDs with at least one checkout | Shared IDs represent households. SQL 03, Python 05 |
| Visits · B and F | Distinct basket IDs and B / H | Group once after checking store, time and household signature | Do not count lines. SQL 02–03, Python 05 |
| Spend · A and revenue per household | Sales / B and sales / H | Same checkout population | Sensitive to right tail. SQL 03, Python 04–05 |
| Trend · growth and bridge | Current sales / previous sales minus one, mean path deltas in USD | Adjacent complete periods, source retail week | Calendar exposure varies. SQL 03, Python 05 and src.revenue_decomposition |
| Assortment · share and concentration | Group dollars / panel dollars, first 80% rank / sold IDs | Product left join, unmapped sales retained | Sold IDs omit non-sellers. SQL 03, Python 04–06 |
| Pricing · deal share | Positive retail discount line dollars / brand dollars | Product ID, unknown brand retained in total | Mix confounds price sensitivity. SQL 03, Python 04 |
| Pairing · support, confidence, lift | Joint baskets / B, joint / A baskets, confidence / second category penetration | Distinct basket-category pairs, exclude unknown and miscellaneous labels from candidates, 1% joint floor | Shared needs confound demand. SQL 03, Python 06 |
| CRM · RFM and return | Days since last trip, distinct baskets, sales. Q4 buyers / September members | Baskets through cutoff, left join future by household including nonbuyers | Tied ranks and relative labels. SQL 04, Python 07 |
| Retention · activity and cadence | Active / original cohort, days absent / median distinct-date gap | Household month, omit future periods. Sparse ranks use panel fallback | First observation may be late. SQL 05 and 10, Python 08 |
| Lists · capture and precision | Selected future dollars / eligible dollars, positives / selected. Recall divides hits by positives. Lift divides precision by prevalence | All prior buyers at March, June and September ends. Next 90 days include zeros. Ties by household ID | High value means future top fifth. Inactive means no visit. SQL 10, Python 08 |
| Offers · redemption | Assigned distinct redeemers / assigned distinct households | Assignment left to validated events by campaign and household. Pool semi join on offer and campaign. Restrict comparisons to contained campaigns | Type A receipt unknown. SQL 06, Python 09 |
| Audience drift | Changed / qualified assignments | Pre-launch 90 days, at least 60 available and two shopping dates. Sparse assignments reported separately | Annual history differs in length. SQL 09, Python 09 |
| Display · contrast | Sum of pair differences / switching pairs | Unique product-store-week lookup, measured selling weeks after week one, both exposures | Fuel and unknown units excluded. No imputed zeros. SQL 07, Python 09 |
| Planning · purchase hurdle | Rounded-up required trips / contacts | Assumed cost divided by margin and incremental basket dollars | No observed profits. Python 10 and src.scenario_analysis |
