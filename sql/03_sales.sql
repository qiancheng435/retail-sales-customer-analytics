-- kpi weekly monthly categories brands departments stores top_products pareto basket_stats pairs
-- Where is demand concentrated?
-- Inputs: baskets, fact_transactions
-- Output: Period, item and directed category pair. Require complete periods for growth and 1% basket support.


create or replace table kpi as
select sum(revenue) sales, count(*) trips, count(distinct household_id) households, avg(revenue) abv,
avg(lines) lines_per_trip, avg(items) items_per_measured_trip, sales/households rph, trips/households frequency
from baskets;

create or replace table weekly as
with w as (select week, min(dt) starting, count(distinct dt)=7 complete, sum(rev) sales from fact_transactions
    group by week)
select *, case when complete and lag(complete) over win then sales/lag(sales) over win-1 end growth,
case when countif(complete) over rolling=4 then avg(sales) over rolling end ma4
from w window win as (order by week), rolling as (order by week rows 3 preceding) order by week;

create or replace table monthly as
with m as (select date_trunc('month', dt) period, sum(rev) sales, count(distinct dt)=day(last_day(period)) complete from fact_transactions
    group by 1)
select *, case when complete and lag(complete) over w then sales/lag(sales) over w-1 end growth from m window w as (order by period) order by period;

create or replace macro contribution(k) as table
select k, sum(rev) sales, sales/sum(sales) over() share, sum(rev) filter(deal)/nullif(sales,0) discount_share,
coalesce(sum(rev) filter(month(dt)=12),0)-coalesce(sum(rev) filter(month(dt)=11),0) dec_change
from fact_transactions
    group by 1 order by sales desc;

create or replace table categories as from contribution(category);

create or replace table brands as from contribution(brand);

create or replace table stores as from contribution(store_id);

create or replace table departments as from contribution(department);

create or replace table top_products as
select product_id, category, product_type, sum(rev) sales from fact_transactions
    group by all order by sales desc,1 limit 20;

create or replace macro curve(k) as table
with base as (select k, sum(rev) sales from fact_transactions
    group by 1)
select row_number() over w/count(*) over() fraction, sum(sales) over w/sum(sales) over() cumulative from base window w as (order by sales desc, k);

create or replace table pareto as select 'Products' kind,* from curve(product_id) union all select 'Households',* from curve(household_id);

create or replace table basket_stats as
select deal, count(*) trips, avg(revenue) abv, quantile_cont(revenue,[.1,.5,.9,.99]) spend, quantile_cont(items,[.1,.5,.9,.99]) size_q, count(items) measured from baskets
    group by deal;

create or replace table presence as
select *, count(*) over(partition by category) base from
(select distinct basket_id, category from fact_transactions where category not in ('Unclassified','COUPON/MISC ITEMS'))
qualify base >= (select trips*.01 from kpi);

create or replace table pairs as
select a.category antecedent, b.category consequent, count(*) joint, joint/max(trips) support, joint/max(a.base) confidence, confidence*max(trips)/max(b.base) lift
from presence a join presence b using(basket_id)
    cross join kpi where a.category<>b.category
group by 1,2 having support>=.01 order by lift desc, confidence desc, antecedent, consequent;
