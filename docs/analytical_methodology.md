# Analytical methodology

## Design choices

- Keep the transaction ledger at line level. Check money in cents and assert checkout identity before rolling up. DuckDB handles large joins. Independently grouped pandas baskets provide a second implementation for the identity, scores and rankings.
- For H × F × A, changing one factor first assigns interaction dollars differently than changing it last. The mean marginal movement over the six paths allocates interactions symmetrically. Every path telescopes to the observed difference. The separate days × daily trips × ticket view tests calendar sensitivity. Never add the two bridges together.
- Compare equal-capacity lists at the same cutoff. Resample paired household outcomes and both fixed list indicators together. The percentile range conditions on membership. It excludes ranking uncertainty and correlated shocks. The final period was previously examined, so it is historical validation rather than a new blind trial.
- Average display differences across switching product-store pairs. Sum squared residual scores by product and by store, subtract the pair intersection, and apply group-count corrections. Use the smaller cluster count minus one for t inference. Week controls and trim rules change weights or samples. The nine exploratory models are not nine independent confirmations.
- Keep cost assumptions outside observed metrics. Check randomization balance, logging and exposure before interpreting a future experiment. Include everyone assigned in its primary denominator.

## Public influences

The [retail notebook sequence](https://github.com/dineshkumarg5/Retail-Sales-Analytics-Dashboard) informed progressive navigation. The [Complete Journey analysis](https://github.com/bnphongdata/Dunnhumby-The-Complete-Journey) motivated explicit staging and coupon selection checks. The [promotion sensitivity study](https://github.com/jagan010101/promotion-sensitivity-using-dunnhumby-complete-journey) motivated perturbing the scoring window before recommending lists.

Airbnb Engineering's [Minerva discussion](https://medium.com/airbnb-engineering/how-airbnb-achieved-metric-consistency-at-scale-f23cc53dea70) motivated one production definition per metric and separately testable reproductions. Microsoft Research's [experimentation checklists](https://www.microsoft.com/en-us/research/wp-content/uploads/2020/06/2019-FabijanDmitrievOlssonBoschVermeerLewis_Three-Key-Checklists_ICSE_SEIP.pdf) and [interpretation pitfalls](https://www.microsoft.com/en-us/research/wp-content/uploads/2020/08/2017-08-KDDMetricInterpretationPitfalls.pdf) informed denominator audits, guardrails and integrity checks. These are methodological references only. No third-party implementations, assets or internal systems are reproduced.
