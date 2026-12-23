-- checks
-- Are line keys reliable?
-- Inputs: transactions, promotions
-- Output: Panel and conflicting placement keys. Count signatures before collapsing baskets.


create or replace table checks as
select count(*) n, count(distinct t) unique_lines, count(distinct basket_id) baskets,
count(distinct (basket_id, household_id, store_id, transaction_timestamp)) signatures,
sum(quantity<=0) invalid_qty, max(quantity) max_qty, sum(sales_value=0) free, sum(sales_value<0) negative,
sum(coupon_disc>sales_value) excess_coupon,
sum(sales_value<>round(sales_value,2)) subcent,
min(transaction_timestamp) first_ts, max(transaction_timestamp) last_ts
from transactions t;

create or replace table promo_keys as
select product_id, store_id, week, count(*) n, count(distinct (display_location, mailer_location)) variants
from promotions
    group by all having count(*)>1;
