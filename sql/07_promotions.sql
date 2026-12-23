-- discounts exposure exposure_category exposure_segment paired
-- What is observable about displays?
-- Inputs: fact_transactions, fact_promotions, rfm
-- Output: Selling cell and switching product-store. Keep unknown exposure outside both treatment arms.


create or replace table discounts as
select avg(deal::int) line_share, sum(rev) filter(deal) discounted, discounted/sum(rev) sales_share,
avg(retail_disc/(rev+retail_disc+coupon_match_disc)) filter(deal) depth from fact_transactions;

-- Restrict the large lookup to observed selling cells before adding attributes.
create or replace table sold as
select distinct product_id, store_id, week from fact_transactions;

create or replace table placements as
select product_id, store_id, week, count(*) records,
case when count(*)>1 then 'Unknown / Unmatched'
when min(display_location) in ('0','A') then
 if(min(mailer_location)='0','No Recorded Promotion','Mailer Only')
else if(min(mailer_location)='0','Display Only','Display + Mailer') end placement
from fact_promotions
    semi join sold using(product_id, store_id, week)
    group by all;

create or replace table observed as
select t.*, segment, records, coalesce(placement,'Unknown / Unmatched') exposure_group
from fact_transactions t join rfm using(household_id)
left join placements using(product_id, store_id, week);

create or replace macro results(k) as table
select k, exposure_group, count(*) n, count(distinct (product_id, store_id, week)) cells,
sum(rev) sales, sum(units) measured_units, sales/cells per_cell
from observed
    group by all order by sales desc;

create or replace table exposure as from results('All');

create or replace table exposure_category as from results(category);

create or replace table exposure_segment as from results(segment);

-- Compare adding a special display to a mailer, within product and store.
create or replace table matched as
with cells as (
select product_id, store_id, week, exposure_group, sum(units) qty from observed
where exposure_group in ('Mailer Only','Display + Mailer') and week>1 and units is not null
    group by all)
select product_id, store_id, avg(qty) filter(exposure_group='Mailer Only') baseline,
avg(qty) filter(exposure_group='Display + Mailer') combined, count(*) n_weeks
from cells
    group by 1,2 having baseline is not null and combined is not null;

create or replace table paired as select avg(combined) combined, avg(baseline) baseline from matched;
