--
-- Which sales survive enrichment?
-- Inputs: Eight source tables
-- Output: One line or checkout, plus lookup and bridge keys. Keep unmatched sales. Mask fuel units.


create or replace view dim_product as from products;

create or replace view dim_campaign as from campaign_descriptions;

create or replace view bridge_household_campaign as select distinct * from campaigns;

create or replace view bridge_coupon_product as select distinct * from coupons;

create or replace view fact_coupon_redemptions as from coupon_redemptions;

create or replace view fact_promotions as from promotions;

create or replace view dim_store as select distinct store_id from transactions;

create or replace view dim_date as select distinct transaction_timestamp::date as day_id, week from transactions;

create or replace table dim_household as
from (select distinct household_id from transactions)
    left join demographics using(household_id);

create or replace table fact_transactions as
select t.*, transaction_timestamp::date as dt, sales_value::decimal(14,2) rev,
round(sales_value-coupon_disc,2) oop, retail_disc>0 deal,
case when product_type not like 'GASOLINE%' then quantity end units,
coalesce(product_category,'Unclassified') category, department, brand, product_type
from transactions t
    left join dim_product using(product_id);

create or replace table baskets as
select household_id, basket_id, dt, sum(rev) revenue, count(*) lines, sum(units) items, bool_or(deal) deal
from fact_transactions
    group by all;
