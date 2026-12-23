--
-- Can historical behavior separate future outcomes?
-- Inputs: baskets, segment_at
-- Output: Household at each cutoff. Use distinct days for gaps and retain nonbuyers.

-- Day zero is included in history. Outcomes begin the following day.
create or replace table customer_history as
with days as (
 select household_id, dt, count(*) trips, sum(revenue) sales
 from baskets
    group by all
), intervals as (
 select *, dt-lag(dt) over(partition by household_id order by dt) gap from days
), stats as (
 select cutoff, household_id, count(*) days_seen, median(gap) median_gap, avg(gap) mean_gap,
 stddev_samp(gap) sd_gap, cutoff-max(dt) recency,
 sum(trips) frequency, sum(sales) monetary,
 sum(if(dt>cutoff-90, sales,0)) prior_sales, sum(if(dt>cutoff-90, trips,0)) prior_trips,
 sum(if(dt>cutoff-30, sales,0))-sum(if(dt>cutoff-60 and dt<=cutoff-30, sales,0)) sales_trend,
 sum(if(dt>cutoff-30, trips,0))-sum(if(dt>cutoff-60 and dt<=cutoff-30, trips,0)) trip_trend
 from intervals
    cross join (values (date '2017-03-31'),(date '2017-06-30'),(date '2017-09-30')) c(cutoff)
 where dt<=cutoff
    group by 1,2
), labels as (
 select date '2017-03-31' cutoff,* from segment_at(date '2017-03-31')
 union all select date '2017-06-30',* from segment_at(date '2017-06-30')
 union all select date '2017-09-30',* from segment_at(date '2017-09-30')
)
select stats.*, segment, rs+fs+ms score,
 case when days_seen>=4 then recency/nullif(median_gap,0) end overdue,
 case when days_seen<4 then 'Sparse' when sd_gap>mean_gap then 'Irregular' else 'Regular' end cadence
from stats join labels using(cutoff, household_id);

create or replace table backtest as
with outcomes as (
 select cutoff, h.household_id, count(dt) filter(dt<=cutoff+30)>0 bought30,
 count(dt) filter(dt<=cutoff+60)>0 bought60, count(dt)>0 bought90,
 count(dt) visits, coalesce(sum(revenue),0) future_sales
 from customer_history h
    left join baskets b on h.household_id=b.household_id
 and b.dt>cutoff and b.dt<=cutoff+90
    group by 1,2
)
select *, future_sales/nullif(prior_sales,0)-1 spend_change,
 visits/nullif(prior_trips,0)-1 frequency_change
from customer_history join outcomes using(cutoff, household_id);
