-- profiles validation thresholds
-- Who returned in Q4?
-- Inputs: baskets, fact_transactions, coupon_redemptions
-- Output: Household scores and segment rates. Earlier rules win ties. Freeze September before validation.


create or replace macro rfm_label(rs, fs, ms) as case
when rs>=4 and fs>=4 and ms>=4 then 'Champions'
when rs<=2 and greatest(fs, ms)>=4 then 'At Risk'
when rs=1 then 'Hibernating'
when fs>=4 then 'Loyal'
when rs>=4 and fs<=2 then 'Recent'
when rs>=3 and greatest(fs, ms)>=3 then 'Potential Loyalists'
else 'Other' end;

create or replace macro segment_at(cutoff) as table
with totals as (
select household_id, cutoff-max(dt) r, count(*) f, sum(revenue) m
from baskets where dt<=cutoff
    group by 1
), scored as (
select *,5-floor(4.999*percent_rank() over(order by r)) rs,
1+floor(4.999*percent_rank() over(order by f)) fs,
1+floor(4.999*percent_rank() over(order by m)) ms from totals
)
select *, rfm_label(rs, fs, ms) segment from scored;

create or replace table rfm as from segment_at((select max(dt) from baskets));

create or replace table thresholds as
select rs score, min(r) min_days, max(r) max_days from rfm
    group by rs;

create or replace table profiles as
with discounts as (select household_id, sum(rev) filter(deal) discounted from fact_transactions
    group by 1),
events as (select household_id, count(*) redemptions from coupon_redemptions
    group by 1)
select segment, count(*) households, households/sum(households) over() share, sum(m) sales, sales/sum(sales) over() contribution,
avg(m) rph, sales/sum(f) abv, avg(f) frequency, avg(r) recency, sum(discounted)/sales discount_share,
count(redemptions)/households redeemed, sum(coalesce(redemptions,0)) events
from rfm join discounts using(household_id)
    left join events using(household_id)
    group by 1 order by sales desc;

create or replace table validation as
with future as (select household_id, sum(revenue) sales from baskets where dt>date '2017-09-30'
    group by 1)
select segment, count(*) eligible, count(sales) buyers, buyers/eligible rate, sum(coalesce(sales,0)) revenue,
revenue/sum(revenue) over() contribution, revenue/eligible per_eligible
from segment_at(date '2017-09-30')
    left join future using(household_id)
    group by 1 order by rate desc;
