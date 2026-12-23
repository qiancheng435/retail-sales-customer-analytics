-- retention activity
-- What share returns by age?
-- Inputs: baskets
-- Output: Cohort and elapsed month. Keep the original base and omit future months.


create or replace table visits as
select *, dt-lag(dt) over(partition by household_id order by dt, basket_id) gap_days,
min(month(dt)) over(partition by household_id) cohort from baskets;

create or replace table activity as
select month(dt) period, count(distinct household_id) active, count(distinct household_id) filter(gap_days is not null)/active repeat_rate,
median(gap_days) median_gap, count(distinct household_id) filter(gap_days>=60) reactivated from visits
    group by 1 order by 1;

create or replace table retention as
with counts as (select cohort, month(dt) period, count(distinct household_id) active from visits
    group by all)
select a.cohort, p-a.cohort age_months, a.active base, coalesce(b.active,0)/a.active rate
from counts a
    cross join range(1,13) t(p)
left join counts b on b.cohort=a.cohort and b.period=p
where a.period=a.cohort and p>=a.cohort order by 1,2;
