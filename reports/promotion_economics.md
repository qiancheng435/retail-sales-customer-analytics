# What would a campaign need to earn?

Illustration only. No historical cost, response lift or realized return enters this model. The audience assumes a larger rollout beyond this panel.

## Assumed inputs in USD

| Case         | Households   | Contact   | Redemption   | Retailer Coupon   | Margin   | Basket   | Fixed     |
|:-------------|:-------------|:----------|:-------------|:------------------|:---------|:---------|:----------|
| Conservative | 10,000       | $0.18     | 20.00%       | $2.00             | 20.00%   | $24.00   | $2,000.00 |
| Base         | 10,000       | $0.12     | 15.00%       | $2.00             | 30.00%   | $30.00   | $1,500.00 |
| Optimistic   | 10,000       | $0.08     | 10.00%       | $2.00             | 40.00%   | $36.00   | $1,000.00 |

Edit [assumptions](../config/scenario_assumptions.yml) using JSON syntax. Contact is per household. Assume one redemption per redeemer. Only the retailer-funded amount enters cost. Set it to zero for fully reimbursed coupons. Basket is incremental revenue before that coupon, after other discounts. Apply gross margin before the separately modeled subsidy.

## Calculated thresholds

| Case         | Cost      | Hurdle     | Trips   | Rate   |
|:-------------|:----------|:-----------|:--------|:-------|
| Conservative | $7,800.00 | $39,000.00 | 1,625   | 16.25% |
| Base         | $5,700.00 | $19,000.00 | 634     | 6.34%  |
| Optimistic   | $3,800.00 | $9,500.00  | 264     | 2.64%  |

Cost equals fixed expense plus audience times contact cost and expected subsidy per contact. Revenue hurdle equals cost divided by margin. Trips round the hurdle divided by basket revenue up to whole transactions. Rate is trips per contact, equivalent to required incremental purchase probability only with one extra trip per converting household. Above 100% that model is infeasible. Higher redemption raises subsidy at fixed response. Require experimental evidence that extra contribution covers costs before expansion.

![Base cost assumptions](figures/sensitivity.png)

## Fixed expense sensitivity at base terms

| Fixed     | Cost      | Hurdle     | Trips   | Rate   |
|:----------|:----------|:-----------|:--------|:-------|
| $0.00     | $4,200.00 | $14,000.00 | 467     | 4.67%  |
| $1,500.00 | $5,700.00 | $19,000.00 | 634     | 6.34%  |
| $3,000.00 | $7,200.00 | $24,000.00 | 800     | 8.00%  |
