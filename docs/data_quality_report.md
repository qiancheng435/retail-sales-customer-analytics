# Data quality and field inventory

Source columns appear with their Parquet types and null counts. Excess rows compare the full tuple with distinct records.

## campaign_descriptions · 27 rows · 0 excess

| column_name   | column_type   |   missing |
|:--------------|:--------------|----------:|
| campaign_id   | VARCHAR       |         0 |
| campaign_type | VARCHAR       |         0 |
| start_date    | DATE          |         0 |
| end_date      | DATE          |         0 |

## campaigns · 6,589 rows · 0 excess

| column_name   | column_type   |   missing |
|:--------------|:--------------|----------:|
| campaign_id   | VARCHAR       |         0 |
| household_id  | VARCHAR       |         0 |

## coupon_redemptions · 2,102 rows · 0 excess

| column_name     | column_type   |   missing |
|:----------------|:--------------|----------:|
| household_id    | VARCHAR       |         0 |
| coupon_upc      | VARCHAR       |         0 |
| campaign_id     | VARCHAR       |         0 |
| redemption_date | DATE          |         0 |

## coupons · 116,204 rows · 4,872 excess

| column_name   | column_type   |   missing |
|:--------------|:--------------|----------:|
| coupon_upc    | VARCHAR       |         0 |
| product_id    | VARCHAR       |         0 |
| campaign_id   | VARCHAR       |         0 |

## demographics · 801 rows · 0 excess

| column_name    | column_type   |   missing |
|:---------------|:--------------|----------:|
| household_id   | VARCHAR       |         0 |
| age            | VARCHAR       |         0 |
| income         | VARCHAR       |         0 |
| home_ownership | VARCHAR       |       233 |
| marital_status | VARCHAR       |       137 |
| household_size | VARCHAR       |         0 |
| household_comp | VARCHAR       |         0 |
| kids_count     | VARCHAR       |         0 |

## products · 92,331 rows · 0 excess

| column_name      | column_type   |   missing |
|:-----------------|:--------------|----------:|
| product_id       | VARCHAR       |         0 |
| manufacturer_id  | VARCHAR       |         0 |
| department       | VARCHAR       |         0 |
| brand            | VARCHAR       |         0 |
| product_category | VARCHAR       |       540 |
| product_type     | VARCHAR       |       528 |
| package_size     | VARCHAR       |     30586 |

## promotions · 20,940,529 rows · 0 excess

| column_name      | column_type   |   missing |
|:-----------------|:--------------|----------:|
| product_id       | VARCHAR       |         0 |
| store_id         | VARCHAR       |         0 |
| display_location | VARCHAR       |         0 |
| mailer_location  | VARCHAR       |         0 |
| week             | INTEGER       |         0 |

## transactions · 1,469,307 rows · 0 excess

| column_name           | column_type   |   missing |
|:----------------------|:--------------|----------:|
| household_id          | VARCHAR       |         0 |
| store_id              | VARCHAR       |         0 |
| basket_id             | VARCHAR       |         0 |
| product_id            | VARCHAR       |         0 |
| quantity              | DOUBLE        |         0 |
| sales_value           | DOUBLE        |         0 |
| retail_disc           | DOUBLE        |         0 |
| coupon_disc           | DOUBLE        |         0 |
| coupon_match_disc     | DOUBLE        |         0 |
| week                  | INTEGER       |         0 |
| transaction_timestamp | TIMESTAMP     |         0 |

## Line diagnostics

|       n |   unique_lines |   baskets |   signatures |   invalid_qty |    max_qty |       free |   negative |   excess_coupon |   subcent | first_ts            | last_ts             |
|--------:|---------------:|----------:|-------------:|--------------:|-----------:|-----------:|-----------:|----------------:|----------:|:--------------------|:--------------------|
| 1469307 |        1469307 |    155848 |       155848 |     8869.0000 | 89638.0000 | 11226.0000 |     0.0000 |       3507.0000 |   20.0000 | 2017-01-01 06:53:26 | 2017-12-31 23:01:20 |

## Discount ranges

|   retail_min |   retail_max |   coupon_min |   coupon_max |   match_min |   match_max |
|-------------:|-------------:|-------------:|-------------:|------------:|------------:|
|      -0.0000 |     130.0200 |      -0.0000 |      55.9300 |     -0.0000 |      7.7000 |

## Product, household and placement joins

| stage            |       n |      revenue |   matched |
|:-----------------|--------:|-------------:|----------:|
| Source           | 1469307 | 4596039.5800 |    1.0000 |
| Product          | 1469307 | 4596039.5800 |    0.9967 |
| RFM              | 1469307 | 4596039.5800 |    1.0000 |
| Unique placement | 1469307 | 4596039.5800 |    0.2221 |

## Placement records per transaction

| records   |       n |      revenue |
|:----------|--------:|-------------:|
| <NA>      | 1142266 | 3691519.7800 |
| 1         |  326346 |  903313.6200 |
| 2         |     695 |    1206.1800 |

## Campaign window

| complete   |   campaigns |   assignments |    events |
|:-----------|------------:|--------------:|----------:|
| False      |           8 |           932 |  101.0000 |
| True       |          19 |          5657 | 2001.0000 |

## Promotion coverage

|   first_week |   last_week |   stores |   n_weeks |
|-------------:|------------:|---------:|----------:|
|            1 |          53 |      112 |        53 |

## Scoring bands

|   score |   min_days |   max_days |   min_trips |   max_trips |   min_sales |   max_sales |
|--------:|-----------:|-----------:|------------:|------------:|------------:|------------:|
|  1.0000 |    26.0000 |   360.0000 |      1.0000 |     16.0000 |      2.0000 |    353.6300 |
|  2.0000 |    10.0000 |    25.0000 |     17.0000 |     32.0000 |    358.4200 |    871.7600 |
|  3.0000 |     4.0000 |     9.0000 |     33.0000 |     55.0000 |    872.9200 |   1628.4900 |
|  4.0000 |     2.0000 |     3.0000 |     56.0000 |     95.0000 |   1628.5800 |   2984.7100 |
|  5.0000 |     0.0000 |     1.0000 |     96.0000 |    780.0000 |   2987.2300 |  24879.7500 |

Remove 4,872 repeated coupon mappings at the bridge. All 6,589 assignments survive campaign and household joins. All 2,102 redemption rows match assignment, coupon pool and campaign dates. Keep repeated events because no event ID distinguishes repeats. Sixteen coupon mappings lack product metadata. Preserve these for pool checks. Demographics cover 801 of 2,469 purchasing households. Leave other attributes missing.

Basket signatures agree with distinct IDs. Keep zero prices and 8,869 zero quantities ($12.52) for reconciliation. No negative quantities. Twenty sub-cent values are floating residuals. Round revenue to cents. Flag 3,507 coupon excesses and avoid interpreting line cash estimates as receipts. Retain high values including $840 lines. Exclude gasoline and missing product types from measured quantities (21,007 lines) because gasoline reaches 89,638 raw units. Retain all revenue including 4,836 unmapped lines ($172.57). Unclassified includes missing categories.

12,785 placement keys have two distinct records. Treat conflicts as unknown. Null records mean no lookup hit. December 25 has no recorded trips. Cause unknown. Suppress growth across incomplete periods.