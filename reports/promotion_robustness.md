# Does the display comparison survive calendar controls?

![Selling weeks](figures/promotion_coefficient_plot.png)

| Model           | Cells   | Pairs   | Stores   | Weeks   | Estimate   | Se    | Lower   | Upper   |
|:----------------|:--------|:--------|:---------|:--------|:-----------|:------|:--------|:--------|
| Raw             | 201,419 | 120,193 | 112      | 52      | 0.074      | 0.064 | -0.053  | 0.200   |
| Matched         | 41,378  | 10,950  | 112      | 52      | 0.078      | 0.017 | 0.045   | 0.112   |
| Pair + week FE  | 41,378  | 10,950  | 112      | 52      | 0.086      | 0.023 | 0.041   | 0.132   |
| Positive FE     | 41,324  | 10,937  | 112      | 52      | 0.086      | 0.023 | 0.041   | 0.132   |
| Price + deal FE | 41,324  | 10,937  | 112      | 52      | 0.060      | 0.020 | 0.020   | 0.101   |
| Two each FE     | 14,655  | 2,070   | 108      | 52      | 0.146      | 0.046 | 0.056   | 0.237   |
| Full weeks FE   | 40,226  | 10,732  | 112      | 51      | 0.087      | 0.023 | 0.041   | 0.132   |
| Before W47 FE   | 32,794  | 9,138   | 111      | 45      | 0.076      | 0.024 | 0.028   | 0.124   |
| Trim volume FE  | 23,381  | 7,950   | 112      | 52      | 0.048      | 0.015 | 0.017   | 0.078   |

SE and limits refer to units per selling week. [Full precision](specifications.csv). Raw weights each measured selling cell once, including stores and products without overlap. Matched gives equal weight to each product–store with both conditions. FE uses one row per selling cell among switchers, removing pair and week means iteratively. Identification depends on residual display variation. These answer different questions.

Weeks 2–53 exclude the opening day. Full weeks also removes week 53 (check the date audit for gaps). Before W47 excludes the late holiday period. Two each requires two weeks per condition. Trim removes products above the 99th percentile of measured volume in the raw comparison. Each restriction retains both exposures per pair. Compare positive-unit FE with price + deal on identical cells. Realized revenue per unit and share of loyalty deal lines may reflect the intervention and purchase mix. Adjusting for them is exploratory.

Two-way cluster variance adds product and store score sums of squares and subtracts pair intersections, each scaled by G/(G−1). Intervals use t with the smaller cluster count minus one. Week effects absorb common levels, leaving possible time dependence, cross-store shoppers and heterogeneous holiday demand. Restricted samples can be especially imprecise. No correction for multiple exploratory specifications.

## Coverage precedes extrapolation

![Placement coverage](figures/promotion_coverage.png)

Unique placement covers 22.2% of lines and 19.7% of revenue across all transactions. [Store, category and month](coverage.csv) include unknowns in totals. Conflicts and missing matches never enter either arm. Coverage does not establish inventory or unsold opportunities. Use the estimates to motivate a store trial only.
