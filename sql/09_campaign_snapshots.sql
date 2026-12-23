-- campaign_windows campaign_segments
-- Which audience existed before launch?
-- Inputs: baskets, dim_campaign, assignments
-- Output: Campaign, lookback and assigned household. Only pre-launch dates enter scores. Keep sparse histories.

-- Rank all observable shoppers before attaching assignments or outcomes.
create or replace table campaign_features as
with windows as (
 select campaign_id, start_date, lookback,
 greatest(date '2017-01-01', start_date-span) first_day
 from dim_campaign
    cross join (values ('60d',60),('90d',90),('Available',10000)) w(lookback, span)
), history as (
 select campaign_id, lookback, start_date, household_id, max(dt) last_seen,
 start_date-max(dt) r, count(*) f, sum(revenue) m, count(distinct dt) shopping_days
 from windows join baskets on dt>=first_day and dt<start_date

    group by 1,2,3,4
), scores as (
 select *,5-floor(4.999*percent_rank() over(partition by campaign_id, lookback order by r)) rs,
 1+floor(4.999*percent_rank() over(partition by campaign_id, lookback order by f)) fs,
 1+floor(4.999*percent_rank() over(partition by campaign_id, lookback order by m)) ms
 from history
)
select w.campaign_id, w.start_date, w.lookback, a.household_id,
 greatest(0, w.start_date-w.first_day) history_days,
 s.last_seen, s.r, coalesce(s.f,0) f, coalesce(s.m,0) m,
 history_days>=60 and coalesce(s.shopping_days,0)>=2 eligible,
 case when not eligible then 'Insufficient history' else rfm_label(s.rs, s.fs, s.ms) end pre_segment
from windows w join bridge_household_campaign a using(campaign_id)
left join scores s using(campaign_id, start_date, lookback, household_id);

create or replace table campaign_segments as
select campaign_id, start_date, campaign_type, complete, lookback, history_days, pre_segment,
 count(*) assigned, countif(eligible) qualified, count(events) filter(events>0) redeemers,
 redeemers/assigned rate, sum(coalesce(events,0)) redemptions,
 redemptions/nullif(redeemers,0) frequency, countif(eligible and pre_segment<>segment) changed
from campaign_features join assignments using(campaign_id, start_date, household_id)
group by all order by start_date, campaign_id, lookback, pre_segment;

create or replace table campaign_windows as
select campaign_id, start_date, campaign_type, complete, lookback, history_days,
 sum(assigned) assigned, sum(qualified) qualified, sum(redeemers) redeemers,
 sum(redeemers)/sum(assigned) rate, sum(redemptions)/nullif(sum(redeemers),0) frequency,
 sum(redeemers) filter(qualified>0)/nullif(sum(qualified),0) eligible_rate,
 sum(changed) changed
from campaign_segments
    group by all order by start_date, campaign_id, lookback;
