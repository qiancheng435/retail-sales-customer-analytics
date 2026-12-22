# Model, dictionary and metric definitions

The [inventory](data_quality_report.md) lists every column, type and missing count. [Source definitions](https://bradleyboehmke.github.io/completejourney/articles/completejourney.html) describe product and household attribute levels.

| Relation | Grain and keys | Use |
|---|---|---|
| transactions → fact_transactions | One scanned line, no guaranteed line ID | Basket ID determines household, store and local timestamp. Product ID may be missing from the catalog. Week is the source promotion key. |
| products → dim_product | product_id | Manufacturer ID, department, category, product type, package and national/private brand class |
| demographics → dim_household | household_id from purchases | Optional age, income, home ownership, marital status, composition, size and children |
| dim_store, dim_date | store_id and day_id respectively | Observed stores and observed dates with week number |
| campaign_descriptions → dim_campaign | campaign_id | Type and inclusive start/end dates |
| campaigns → bridge_household_campaign | household_id × campaign_id | Assigned households |
| coupons → bridge_coupon_product | campaign_id × coupon_upc × product_id after deduplication | Many eligible products per offer. Type A recipients receive a selection of 16. |
| coupon_redemptions → fact_coupon_redemptions | Redemption event with household, campaign, UPC and date | No event ID. Validate against assignment and use a semi join to the coupon pool. |
| promotions → fact_promotions | Placement record by product, store, week and two location codes | Reduce to one lookup row per sold key before joining. |

## Revenue and trips

Retailer revenue sums sales_value rounded to cents. Retail loyalty savings and retailer coupon matches already reduce revenue. Manufacturer coupons are reimbursed. Estimated customer cash equals revenue less coupon_disc. Never subtract retail_disc or coupon_match_disc again. Observed discounts are positive magnitudes or zero. The dictionary's price examples require care with signs. Reconstruct a pre-retailer-discount reference as revenue plus retail_disc plus coupon_match_disc. Depth averages retail_disc divided by this reference on loyalty lines. Deal share uses retail_disc > 0, by line count or associated revenue. A deal basket contains any such line.

Average basket value divides revenue by distinct baskets. Frequency and revenue per household divide trips and sales by distinct purchasing households. Items sum reported quantities for known non-gasoline product types per basket with measured items. Basket quantiles are p10, p50, p90 and p99. Contributions divide sales by all sales. The Pareto threshold takes the first cumulative crossing in descending revenue order, breaking ties by ID. Growth is current / previous − 1, requiring every calendar day in both periods. Four-week smoothing requires four complete weeks. December changes are raw differences only. Category pairs count distinct baskets. Support = joint / all baskets, confidence = joint / antecedent, lift = confidence / consequent prevalence. A 1% floor requires at least 1,559 trips and limits sparse coincidences.

## Household scoring and retention

Use every purchasing household through Dec 31. R measures elapsed days, F counts trips and M sums revenue. Rank each by percent_rank, assigning five bands using floor(4.999 × rank), adding one for F and M and subtracting from five for R. Ties share scores. Bands tolerate skew and can be unequal. See [observed ranges](data_quality_report.md#scoring-bands).

Apply in order. Champions score at least four on all dimensions. At Risk combines R ≤ 2 with F or M ≥ 4, isolating unusually valuable inactive households. Hibernating takes remaining R = 1. Loyal has F ≥ 4. Recent has R ≥ 4 and F ≤ 2. Potential Loyalists have R ≥ 3 and F or M ≥ 3. Other captures the balance. These operating rules are exploratory. Refit ranks on Jan–Sep only for validation. Q4 denominators include all 2,446 September-eligible households, excluding 23 first seen later. Annual campaign and segment cross-tabs are retrospective and unsuitable for targeting without rescoring.

Active means at least one monthly trip. Repeat rate counts active households with a trip after any earlier observed basket, including same-day repeats. Reactivation requires a gap of at least 60 days, a working rule beyond the year-end 80th percentile recency. Intervals use consecutive basket dates. Cohort rates divide active households by original observed cohort size, allowing subsequent returns. Zero fills elapsed months only. Panel selection, unknown prior purchases and right censoring limit acquisition and churn inference.

## Promotion denominators

Redeemers are distinct assigned households with a valid event. Divide by distinct assigned households within each campaign or pooled group. Frequency divides events by redeemers. Separate campaigns crossing the year boundary. Calendar containment does not prove complete logging. Redemptions in annual RFM profiles use all households as denominator. No coupon issuance rate is identifiable.

Display 0 or A (ordinary in-shelf per vignette example) indicates no special display. Codes 1–7 and 9 indicate special placement. Mailer 0 means absent and other documented codes indicate advertising. No Recorded Promotion therefore means no special placement or mailer on a matched row. All such observations here are A/0. Absent and conflicting records remain unknown. Only 112 of 457 transaction stores appear in promotions. Average sales divide by distinct selling product–store–weeks within each slice. Segment cells can overlap. No inventory or assortment denominator exists to impute zeros. See [paired uncertainty](../reports/display_study.md).
