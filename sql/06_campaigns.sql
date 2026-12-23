-- performance by_type by_segment
-- Who redeemed in the offer window?
-- Inputs: campaigns, dim_campaign, bridge_coupon_product, fact_coupon_redemptions, rfm
-- Output: Assignment then campaign, type or segment. A pool match validates eligibility without multiplying events.


create or replace table assignments as
with valid as (
select household_id, campaign_id, count(*) events
from fact_coupon_redemptions join dim_campaign using(campaign_id)
semi join bridge_coupon_product using(campaign_id, coupon_upc)
where redemption_date between start_date and end_date
    group by all)
select *, start_date>=date '2017-01-01' and end_date<=date '2017-12-31' complete
from bridge_household_campaign join dim_campaign using(campaign_id)
left join rfm using(household_id)
    left join valid using(household_id, campaign_id);

create or replace macro response(k) as table
select k, complete, count(*) invitations, count(distinct household_id) reach,
count(distinct household_id) filter(events>0) redeemers, redeemers/reach rate,
sum(coalesce(events,0)) redemptions, redemptions/nullif(redeemers,0) frequency
from assignments
    group by all order by rate desc, 1, complete;

create or replace table performance as from response(campaign_id) join dim_campaign using(campaign_id);

create or replace table by_type as from response(campaign_type);

create or replace table by_segment as from response(segment);
