"""Quality diagnostics computed from the same views as the sales reports."""


def missing_dates(db) -> str:
    """List missing panel dates without inferring the reason for an absence."""
    dates = db.execute("""
        select strftime(d,'%B %d') from generate_series(
          date '2017-01-01', date '2017-12-31', interval 1 day) t(d)
        anti join dim_date on d=day_id order by d
    """).fetchall()
    return ", ".join(day for day, in dates) or "None"


def quality_notes(db) -> str:
    """Return aggregate exceptions. Preserve transaction lines and repeated events."""

    def count(table):
        return db.execute(f"select count(*) from {table}").fetchall()[0][0]

    mappings = count("coupons") - count("bridge_coupon_product")
    orphan = count("bridge_coupon_product anti join products using(product_id)")
    matched = count("dim_household semi join demographics using(household_id)")
    events = db.execute("select coalesce(sum(events),0) from assignments").fetchall()[
        0
    ][0]
    conflicts = count("promo_keys where variants>1")
    checks = db.sql("from checks").df().iloc[0]
    line = db.sql("""
        select countif(quantity=0) zeros_n, sum(rev) filter(quantity=0) zeros_sales,
               countif(quantity<0) negatives, max(rev) peak,
               countif(units is null) excluded,
               max(quantity) filter(product_type like 'GASOLINE%') fuel,
               countif(brand is null) unknown_n, sum(rev) filter(brand is null) unknown_sales
        from fact_transactions
    """).df().iloc[0]
    return f"""Remove {mappings:,.0f} repeated coupon mappings at the bridge. {count('assignments'):,.0f} of {count('bridge_household_campaign'):,.0f} assignments survive campaign enrichment. {events:,.0f} of {count('coupon_redemptions'):,.0f} redemption rows match assignment, coupon pool and dates. Preserve repeated events without an event ID and keep {orphan:,.0f} mappings lacking product metadata for pool checks. Demographics cover {matched:,.0f} of {count('dim_household'):,.0f} purchasing households. Leave unknown attributes missing.

There are {checks.signatures:,.0f} basket signatures and {checks.baskets:,.0f} distinct basket IDs. Keep {checks.free:,.0f} zero prices and {line.zeros_n:,.0f} zero quantities (${line.zeros_sales:,.2f}) for reconciliation. Negative quantities total {line.negatives:,.0f}. Round {checks.subcent:,.0f} sub-cent values to cents. Flag {checks.excess_coupon:,.0f} coupon excesses and avoid interpreting line cash estimates as receipts. Retain purchases through ${line.peak:,.2f}. Exclude gasoline and missing product types from measured quantities ({line.excluded:,.0f} lines). Gasoline reaches {line.fuel:,.0f} raw units. Keep {line.unknown_n:,.0f} lines with unknown brand (${line.unknown_sales:,.2f}) in revenue.

Treat {conflicts:,.0f} conflicting placement keys and missing lookups as unknown. Suppress growth across incomplete periods. Dates without recorded trips (cause unknown) — {missing_dates(db)}."""
