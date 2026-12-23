from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
from plotly.offline import get_plotlyjs


def read(n):
    return pd.read_csv("data/exports/" + n + ".csv")


def main() -> None:
    navy = "#143354"
    teal = "#007e80"
    orange = "#cc5916"
    html = (
        """<!doctype html><meta charset=utf-8><title>Retail | 2017</title>
<style>
body{margin:0;background:#eef3f7;color:#143354;font:15px Arial;min-width:1100px}
header{background:#112d4b;color:white;padding:20px 4%;display:flex;align-items:center;gap:15px}
strong{font-size:22px;margin-right:auto}button,select{padding:9px 15px;border:0;border-radius:5px;color:#163453;background:#e7eff5;font-weight:bold;cursor:pointer}
.active{background:#007e80;color:white}main{display:none;margin:18px 4%;grid-template-columns:repeat(12,1fr);gap:14px}
article,section{background:white;border-radius:9px;padding:16px;box-shadow:0 2px 4px #102d4810;min-width:0}
section{grid-column:span 3;border-top:3px solid #007e80;color:#506579}
b{display:block;font-size:27px;margin-top:7px;color:#143354}h3{margin:0;font-size:17px}
footer{grid-column:span 12;color:#435971}select{float:right;padding:4px}
</style><script>"""
        + get_plotlyjs()
        + """</script><header><strong>Retail insights　 /　 2017</strong>
<button onclick="show(0)">Sales overview</button><button onclick="show(1)">Customer insights</button><button onclick="show(2)">Promotion performance</button></header>"""
    )

    def cards(data):
        nonlocal html
        html += "<main>" + "".join(f"<section>{k}<b>{v}</b></section>" for k, v in data)

    from itertools import count

    panel_ids = count(1)

    def panel(title, traces, width=6, **layout):
        nonlocal html
        fig = go.Figure(traces)
        fig.update_layout(
            height=245,
            margin=dict(t=18, l=8, b=25, r=22),
            font=dict(family="Arial", color=navy, size=12),
            colorway=[teal, orange, navy],
            template="plotly_white",
            legend=dict(orientation="h", y=-0.12),
            **layout,
        )
        fig.update_xaxes(automargin=True, gridcolor="#edf1f5")
        fig.update_yaxes(automargin=True, gridcolor="#edf1f5")
        html += (
            f'<article style="grid-column:span {width}"><h3>{title}</h3>'
            + fig.to_html(
                full_html=False,
                div_id=f"retail-panel-{next(panel_ids)}",
                include_plotlyjs=False,
                config=dict(displayModeBar=False, responsive=True),
            )
            + "</article>"
        )

    def bar(title, labels, values, fmt=".1%", width=6):
        panel(
            title,
            [
                go.Bar(
                    y=list(labels),
                    x=list(values),
                    orientation="h",
                    marker_color=[orange] + [teal] * (len(values) - 1),
                    text=[format(v, fmt) for v in values],
                    textposition="auto",
                )
            ],
            width,
            yaxis=dict(autorange="reversed", type="category"),
            xaxis=dict(tickformat=fmt),
        )

    def end(note):
        nonlocal html
        html += "<footer>" + note + "</footer></main>"

    k = read("kpi").iloc[0]
    cards(
        [
            ("Retailer revenue", f"${k.sales:,.2f}"),
            ("Shopping baskets", f"{k.trips:,.0f}"),
            ("Purchasing households", f"{k.households:,.0f}"),
            ("Average basket", f"${k.abv:.2f}"),
        ]
    )
    w = read("weekly").query("complete")
    panel(
        "Weekly revenue · USD | complete weeks",
        [
            go.Scatter(x=w.week.tolist(), y=w[c].tolist(), name=n, mode="lines")
            for c, n in [("sales", "Revenue"), ("ma4", "4-week mean")]
        ],
        7,
        yaxis=dict(tickformat="$~s"),
    )
    a = read("categories").head(8)
    bar("Leading categories · share of sales", a.category, a.share, width=5)
    a = read("top_products").head(6)
    bar(
        "Top products · revenue USD",
        a.product_id.astype(str) + " · " + a.product_type.str.slice(0, 25),
        a.sales,
        ",.0f",
        5,
    )
    curves = []
    for label, g in read("pareto").groupby("kind"):
        s = g.iloc[:: max(1, len(g) // 200)]
        curves.append(
            go.Scatter(
                x=s.fraction.tolist(), y=s.cumulative.tolist(), name=label, mode="lines"
            )
        )
    panel(
        "Cumulative revenue · top share first",
        curves,
        4,
        xaxis=dict(tickformat=".0%"),
        yaxis=dict(tickformat=".0%"),
    )
    a = read("basket_stats").sort_values("deal", ascending=False)
    bar("Basket USD · loyalty deal", ["Any", "None"], a.abv, ".2f", 3)
    end(
        "All observed trips · Week 1 covers one day and week 53 lacks Dec 25. Coupon/Misc includes gasoline. Basket differences reflect shopping mix."
    )
    p = read("profiles")
    champions = p.loc[p.segment.eq("Champions")].iloc[0]
    v = read("validation").set_index("segment").loc[p.segment]
    cards(
        [
            ("Year-end Champions", champions.households),
            ("Champion revenue share", f"{champions.contribution:.1%}"),
            ("September cohort", f"{v.eligible.sum():,}"),
            ("Q4 purchase rate", f"{v.buyers.sum()/v.eligible.sum():.1%}"),
        ]
    )
    bar("Year-end household mix", p.segment, p.share, width=4)
    bar("Annual revenue share", p.segment, p.contribution, width=4)
    bar("Q4 buyers / September segment", p.segment, v.rate, width=4)
    h = read("retention").pivot(index="cohort", columns="age_months", values="rate")
    panel(
        "Monthly retention · first observed month × months elapsed",
        [
            go.Heatmap(
                z=h.values.tolist(),
                x=h.columns.tolist(),
                y=h.index.tolist(),
                zmin=0,
                zmax=1,
                colorscale=["#f0f6fa", teal, navy],
                colorbar=dict(tickformat=".0%"),
                hoverongaps=False,
            )
        ],
        6,
        yaxis=dict(autorange="reversed", dtick=1),
        xaxis=dict(dtick=1),
    )
    panel(
        "Year-end RFM · averages per household",
        [
            go.Table(
                columnwidth=[2, 1, 1, 1.2],
                header=dict(
                    values=["Segment", "Days", "Trips", "Sales USD"],
                    fill_color=navy,
                    font_color="white",
                ),
                cells=dict(
                    values=[p.segment.tolist()]
                    + [p[c].round(1).tolist() for c in ["recency", "frequency", "rph"]],
                    height=26,
                    fill_color="#edf4f8",
                ),
            )
        ],
    )
    end(
        "September scores use Jan–Sep only. Q4 rates include households with zero trips. Cohort blanks indicate future months. First observed purchase may follow earlier shopping."
    )
    a = read("performance").query("complete").sort_values("rate", ascending=False)
    d = read("discounts").iloc[0]
    e = read("exposure")
    cards(
        [
            ("Loyalty deal · line share", f"{d.line_share:.1%}"),
            ("Mean depth · deal lines", f"{d.depth:.1%}"),
            ("Campaigns inside 2017", len(a)),
            (
                "Unknown placement · lines",
                f"{e.loc[e.exposure_group.eq('Unknown / Unmatched'), 'n'].sum()/e.n.sum():.1%}",
            ),
        ]
    )
    bar(
        "Top campaigns · redeeming / assigned households",
        "#" + a.campaign_id.head(8).astype(str),
        a.rate.head(8),
    )
    panel(
        '<select onchange="filterType(this)"><option>All</option><option>Type A</option><option>Type B</option><option>Type C</option></select>Assigned households vs. redemption rate',
        [
            go.Scatter(
                name=n,
                x=g.reach.tolist(),
                y=g.rate.tolist(),
                text=g.campaign_id.astype(str).tolist(),
                mode="markers",
                marker_size=12,
            )
            for n, g in a.groupby("campaign_type")
        ],
        xaxis=dict(title=""),
        yaxis=dict(tickformat=".0%"),
    )
    bar("Deal sales / segment sales", p.segment, p.discount_share, width=4)
    bar("USD per selling product–store–week", e.exposure_group, e.per_cell, ".2f", 5)
    m = read("paired").iloc[0]
    bar(
        "Paired units / selling week",
        ["Both", "Mailer"],
        [m.combined, m.baseline],
        ".3f",
        3,
    )
    end(
        "Campaigns contained in 2017 only. Both = special display + mailer. Paired chart uses the same products and stores across conditions. Observational results exclude unsold weeks."
    )
    html += """<script>
function show(i){document.querySelectorAll('main').forEach((el,j)=>{el.style.display=i===j?'grid':'none';document.querySelectorAll('header button')[j].classList.toggle('active',i===j)});window.dispatchEvent(new Event('resize'))}
function filterType(s){let g=s.closest('article').querySelector('.js-plotly-plot');Plotly.restyle(g,{visible:g.data.map(t=>s.value==='All'||s.value===t.name)})}
show(0)
</script>"""
    Path("dashboard/retail_dashboard.html").write_text(html)

    # A separate print-friendly view makes cohort sizes visible beside the rates.
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import seaborn as sns

    sizes = read("retention").groupby("cohort").base.max()
    fig, ax = plt.subplots(figsize=(12, 7))
    sns.heatmap(
        h,
        annot=True,
        fmt=".0%",
        mask=h.isna(),
        cmap=sns.light_palette(teal, as_cmap=True),
        vmin=0,
        vmax=1,
        cbar=False,
        linewidths=0.8,
        ax=ax,
    )
    ax.set_yticklabels([f"{i:02}   ·   n={v:,}" for i, v in sizes.items()], rotation=0)
    ax.set(
        xlabel="Months since first observed purchase",
        ylabel="2017 cohort month and size",
    )
    ax.set_title(
        "Share of each household cohort shopping again by month",
        loc="left",
        color=navy,
        pad=20,
        fontsize=16,
    )
    fig.text(
        0.03,
        0.02,
        "Month 0 includes the first observed trip. Blank cells extend beyond December. Small cohorts can produce volatile rates.",
        color=navy,
    )
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig("dashboard/retention.png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    main()
