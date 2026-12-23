-- growth coverage
-- What changed in May?
-- Inputs: fact_transactions, observed
-- Output: Category dollar movement and weekly coverage. A zero net change makes relative contributions undefined.

-- May vs April, both with observations on every calendar day.
create or replace table growth as
with changes as (
select category, sum(case when month(dt)=5 then rev else -rev end) change_usd
from fact_transactions where month(dt) in (4,5)
    group by 1)
select *, change_usd/nullif(sum(change_usd) over(),0) share_of_net_change from changes order by change_usd desc;

create or replace table coverage as
select week, count(*) lines, countif(records=1)/count(*) usable, countif(records is null) unmatched,
countif(records>1) conflicting from observed
    group by week order by week;
