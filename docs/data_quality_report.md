# Data quality and field inventory

Source columns appear with their Parquet types and null counts. Excess rows compare the full tuple with distinct records.

## campaign_descriptions · 27 rows · 0 excess

| Column Name   | Column Type   | Missing   |
|:--------------|:--------------|:----------|
| campaign_id   | VARCHAR       | 0         |
| campaign_type | VARCHAR       | 0         |
| start_date    | DATE          | 0         |
| end_date      | DATE          | 0         |

## campaigns · 6,589 rows · 0 excess

| Column Name   | Column Type   | Missing   |
|:--------------|:--------------|:----------|
| campaign_id   | VARCHAR       | 0         |
| household_id  | VARCHAR       | 0         |

## coupon_redemptions · 2,102 rows · 0 excess

| Column Name     | Column Type   | Missing   |
|:----------------|:--------------|:----------|
| household_id    | VARCHAR       | 0         |
| coupon_upc      | VARCHAR       | 0         |
| campaign_id     | VARCHAR       | 0         |
| redemption_date | DATE          | 0         |

## coupons · 116,204 rows · 4,872 excess

| Column Name   | Column Type   | Missing   |
|:--------------|:--------------|:----------|
| coupon_upc    | VARCHAR       | 0         |
| product_id    | VARCHAR       | 0         |
| campaign_id   | VARCHAR       | 0         |

## demographics · 801 rows · 0 excess

| Column Name    | Column Type   | Missing   |
|:---------------|:--------------|:----------|
| household_id   | VARCHAR       | 0         |
| age            | VARCHAR       | 0         |
| income         | VARCHAR       | 0         |
| home_ownership | VARCHAR       | 233       |
| marital_status | VARCHAR       | 137       |
| household_size | VARCHAR       | 0         |
| household_comp | VARCHAR       | 0         |
| kids_count     | VARCHAR       | 0         |

## products · 92,331 rows · 0 excess

| Column Name      | Column Type   | Missing   |
|:-----------------|:--------------|:----------|
| product_id       | VARCHAR       | 0         |
| manufacturer_id  | VARCHAR       | 0         |
| department       | VARCHAR       | 0         |
| brand            | VARCHAR       | 0         |
| product_category | VARCHAR       | 540       |
| product_type     | VARCHAR       | 528       |
| package_size     | VARCHAR       | 30,586    |

## promotions · 20,940,529 rows · 0 excess

| Column Name      | Column Type   | Missing   |
|:-----------------|:--------------|:----------|
| product_id       | VARCHAR       | 0         |
| store_id         | VARCHAR       | 0         |
| display_location | VARCHAR       | 0         |
| mailer_location  | VARCHAR       | 0         |
| week             | INTEGER       | 0         |

## transactions · 1,469,307 rows · 0 excess

| Column Name           | Column Type   | Missing   |
|:----------------------|:--------------|:----------|
| household_id          | VARCHAR       | 0         |
| store_id              | VARCHAR       | 0         |
| basket_id             | VARCHAR       | 0         |
| product_id            | VARCHAR       | 0         |
| quantity              | DOUBLE        | 0         |
| sales_value           | DOUBLE        | 0         |
| retail_disc           | DOUBLE        | 0         |
| coupon_disc           | DOUBLE        | 0         |
| coupon_match_disc     | DOUBLE        | 0         |
| week                  | INTEGER       | 0         |
| transaction_timestamp | TIMESTAMP     | 0         |

## Line diagnostics

| Rows      | Unique Lines   | Baskets   | Signatures   | Invalid Qty   | Max Qty   | Free   | Negative   | Excess Coupon   | Subcent   | First Ts            | Last Ts             |
|:----------|:---------------|:----------|:-------------|:--------------|:----------|:-------|:-----------|:----------------|:----------|:--------------------|:--------------------|
| 1,469,307 | 1,469,307      | 155,848   | 155,848      | 8,869         | 89,638    | 11,226 | 0          | 3,507           | 20        | 2017-01-01 06:53:26 | 2017-12-31 23:01:20 |

## Discount ranges

| Retail Min   | Retail Max   | Coupon Min   | Coupon Max   | Match Min   | Match Max   |
|:-------------|:-------------|:-------------|:-------------|:------------|:------------|
| $-0.00       | $130.02      | $-0.00       | $55.93       | $-0.00      | $7.70       |

## Product, household and placement joins

| Stage            | Rows      | Revenue       | Matched   |
|:-----------------|:----------|:--------------|:----------|
| Source           | 1,469,307 | $4,596,039.58 | 100.00%   |
| Product          | 1,469,307 | $4,596,039.58 | 99.67%    |
| RFM              | 1,469,307 | $4,596,039.58 | 100.00%   |
| Unique placement | 1,469,307 | $4,596,039.58 | 22.21%    |

## Placement records per transaction

| Records   | Rows      | Revenue       |
|:----------|:----------|:--------------|
| —         | 1,142,266 | $3,691,519.78 |
| 1         | 326,346   | $903,313.62   |
| 2         | 695       | $1,206.18     |

## Campaign window

| Complete   | Campaigns   | Assignments   | Events   |
|:-----------|:------------|:--------------|:---------|
| True       | 19          | 5,657         | 2,001    |
| False      | 8           | 932           | 101      |

## Promotion coverage

| First Week   | Last Week   | Stores   | N Weeks   |
|:-------------|:------------|:---------|:----------|
| 1            | 53          | 112      | 53        |

## Scoring bands

| Score   | Min Days   | Max Days   | Min Trips   | Max Trips   | Min Sales   | Max Sales   |
|:--------|:-----------|:-----------|:------------|:------------|:------------|:------------|
| 1       | 26         | 360        | 1           | 16          | $2.00       | $353.63     |
| 2       | 10         | 25         | 17          | 32          | $358.42     | $871.76     |
| 3       | 4          | 9          | 33          | 55          | $872.92     | $1,628.49   |
| 4       | 2          | 3          | 56          | 95          | $1,628.58   | $2,984.71   |
| 5       | 0          | 1          | 96          | 780         | $2,987.23   | $24,879.75  |

Remove 4,872 repeated coupon mappings at the bridge. All 6,589 assignments survive campaign and household joins. All 2,102 redemption rows match assignment, coupon pool and campaign dates. Keep repeated events because no event ID distinguishes repeats. Sixteen coupon mappings lack product metadata. Preserve these for pool checks. Demographics cover 801 of 2,469 purchasing households. Leave other attributes missing.

Basket signatures agree with distinct IDs. Keep zero prices and 8,869 zero quantities ($12.52) for reconciliation. No negative quantities. Twenty sub-cent values are floating residuals. Round revenue to cents. Flag 3,507 coupon excesses and avoid interpreting line cash estimates as receipts. Retain high values including $840 lines. Exclude gasoline and missing product types from measured quantities (21,007 lines) because gasoline reaches 89,638 raw units. Retain all revenue including 4,836 unmapped lines ($172.57). Unclassified includes missing categories.

12,785 placement keys have two distinct records. Treat conflicts as unknown. Null records mean no lookup hit. December 25 has no recorded trips. Cause unknown. Suppress growth across incomplete periods.