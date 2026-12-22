import pandas as pd

RATES = set(
    "share contribution discount_share redeemed rate repeat_rate growth support confidence share_of_net_change sales_share depth line_share matched eligible_rate reclassified precision recall capture inactivity bought30 bought60 bought90 spend_drop visit_drop coverage revenue_share margin redemption".split()
)
USD = set(
    "sales revenue abv rph per_eligible discounted per_cell ma4 change_usd min_sales max_sales per_selected future_sales cost hurdle fixed contact retailer_coupon basket dec_change".split()
)


def table(x):
    def fmt(k, v):
        if isinstance(v, (list, tuple)) or hasattr(v, "shape") and v.shape:
            return " / ".join(f"${z:,.2f}" if k == "spend" else f"{z:,.1f}" for z in v)
        if pd.isna(v):
            return "—"
        if k in RATES:
            return f"{v:.2%}"
        if k in USD or k.endswith(("_min", "_max")):
            return f"${v:,.2f}"
        if (
            isinstance(v, (float, int))
            and not isinstance(v, bool)
            and not k.endswith("_id")
        ):
            return f"{v:,.0f}" if float(v).is_integer() else f"{v:,.3f}"
        return str(v)

    names = {
        "n": "Rows",
        "abv": "Avg basket",
        "rph": "Sales / household",
        "ma4": "4-week mean",
        "per_cell": "Sales / cell",
        "f": "Baskets",
        "m": "Revenue",
        "rs": "Recency score",
        "spend": "Spend quantiles",
        "size_q": "Size quantiles",
        "rate": "Rate",
        "" + "'All'": "Scope",
    }
    return pd.DataFrame(
        {
            names.get(k, k.replace("_", " ").title()): [fmt(k, v) for v in x[k]]
            for k in x
        }
    ).to_markdown(index=False, disable_numparse=True)
