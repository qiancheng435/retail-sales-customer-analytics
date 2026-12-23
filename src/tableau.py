"""Build a portable Tableau workbook from anonymous aggregate extracts."""

from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from tempfile import TemporaryDirectory
import duckdb


def main() -> None:
    from tableauhyperapi import (
        HyperProcess,
        Telemetry,
        Connection,
        CreateMode,
        SqlType,
        TableDefinition,
        TableName,
        Inserter,
    )
    import xml.etree.ElementTree as E

    db = duckdb.connect("data/local.duckdb", read_only=True)
    queries = {
        "Sales": """with a as (select *,dense_rank() over(order by total desc,category) pos from
(select *,sum(rev) over(partition by category) total from fact_transactions))
select strftime(dt,'%m  %b') as "Month",coalesce(brand,'Unknown') as "Brand",
case when pos<=10 then category else 'Other categories' end as "Category",
case when deal then 'Loyalty deal' else 'Regular' end as "Pricing",
sum(rev)::double as "Revenue",count(*)::double as "Lines" from a group by all""",
        "Customer": """select p.segment as "Segment",p.households::double as "Households",p.sales::double as "Sales",p.frequency::double as "Trips", p.discount_share*100 as "Discount", v.rate*100 as "Return" from profiles p join validation v using(segment)""",
        "Offers": """select campaign_type as "Type",'#'||lpad(campaign_id,2,'0') as "Campaign",reach::double as "Reach",redemptions::double as "Events",rate*100 as "Rate" from performance where complete""",
        "Placement": """select exposure_group as "Placement",per_cell::double as "Dollars" from exposure""",
        "Cohorts": """select lpad(cohort::varchar,2,'0') as "Cohort",lpad(age_months::varchar,2,'0') as "Age",rate*100 as "Active" from retention""",
        "Targeting": """with t as (select * from 'reports/strategies.csv'
          where cutoff=date '2017-09-30' and capacity=20)
        select v.strategy as "Strategy",100*v.capture as "Capture",
        100*v.precision as "Precision",100*i.inactivity as "Inactive",100*i.recall as "Recall"
        from t v join t i using(strategy) where v.goal='Value' and i.goal='Inactive'""",
        "Launch": """select pre_segment as "Audience",sum(assigned)::double as "Assigned",
        sum(redeemers)::double as "Redeemers",100*sum(redeemers)/sum(assigned) as "Response",
        100*sum(changed)/nullif(sum(qualified),0) as "Changed"
        from 'reports/campaign_segments.csv' where complete and lookback='90d' group by 1""",
        "Sensitivity": """select model as "Model",estimate as "Difference",pairs::double as "Pairs",
        lower as "Low",upper as "High",upper-lower as "Span",se as "Error" from 'reports/specifications.csv'""",
    }
    root = E.Element(
        "workbook",
        {
            "version": "18.1",
            "source-build": "2026.3.0 (20263.26.1214.1327)",
            "source-platform": "mac",
        },
    )

    def add(p, tag, **attrs):
        return E.SubElement(
            p, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()}
        )

    sources = add(root, "datasources")
    actions = add(root, "actions")
    sheets = add(root, "worksheets")
    boards = add(root, "dashboards")
    windows = add(root, "windows", source_height=900)
    cols = {}

    def extract(name, sql):
        result = db.execute(sql)
        cols[name] = [(x[0], str(x[1]) == "VARCHAR") for x in result.description]
        rows = result.fetchall()
        print(name, len(rows))
        if name == "Sales":
            assert round(sum(r[-2] for r in rows), 2) == float(
                db.execute("select sum(rev) from fact_transactions").fetchall()[0][0]
            )
        path = f"Data/{name}.hyper"
        table = TableDefinition(
            TableName("Extract", "Extract"),
            [
                TableDefinition.Column(c, SqlType.text() if dim else SqlType.double())
                for c, dim in cols[name]
            ],
        )
        with Connection(
            h.endpoint, str(folder / path), CreateMode.CREATE_AND_REPLACE
        ) as con:
            con.catalog.create_schema("Extract")
            con.catalog.create_table(table)
            with Inserter(con, table) as ins:
                ins.add_rows(rows)
                ins.execute()
        pack.write(folder / path, path)
        ds = add(
            sources,
            "datasource",
            inline="true",
            name=name,
            caption=name,
            version="18.1",
        )
        conn = add(ds, "connection", **{"class": "federated"})
        child = add(
            add(conn, "named-connections"),
            "named-connection",
            caption=name,
            name="hyper." + name,
        )
        add(
            child,
            "connection",
            **{"class": "hyper"},
            dbname=path,
            schema="Extract",
            tablename="Extract",
            server="",
        )
        add(
            conn,
            "relation",
            connection="hyper." + name,
            name="Extract",
            table="[Extract].[Extract]",
            type="table",
        )
        records = add(conn, "metadata-records")
        for i, (c, dim) in enumerate(cols[name]):
            rec = add(records, "metadata-record", **{"class": "column"})
            for key, value in [
                ("remote-name", c),
                ("remote-type", 129 if dim else 5),
                ("local-name", f"[{c}]"),
                ("parent-name", "[Extract]"),
                ("remote-alias", c),
                ("ordinal", i),
                ("local-type", "string" if dim else "real"),
                ("aggregation", "Count" if dim else "Sum"),
            ]:
                add(rec, key).text = str(value)
            add(
                ds,
                "column",
                name=f"[{c}]",
                datatype="string" if dim else "real",
                role="dimension" if dim else "measure",
                type="nominal" if dim else "quantitative",
            )

    def zone(x, y, w, height, **kw):
        z = add(
            zones,
            "zone",
            id=len(zones) + 1,
            x=round(x * 100000 / 1100),
            y=round(y * 100000 / 740),
            w=round(w * 100000 / 1100),
            h=round(height * 100000 / 740),
            **kw,
        )
        return z

    def text(x, y, w, height, label, size, color, bg):
        z = zone(x, y, w, height, type_v2="text")
        add(
            add(z, "formatted-text"), "run", fontsize=size, bold="true", fontcolor=color
        ).text = ("  " + label)
        add(add(z, "zone-style"), "format", attr="background-color", value=bg)

    def chart(i, title, src, dim, val, kind="Bar", other=None, interactive=True):
        x, y, w, height = layout[i]
        text(x, y, w, 32, title, 12, "#173c40", "#ffffff")
        ws = add(sheets, "worksheet", name=title)
        table = add(ws, "table")
        view = add(table, "view")
        add(add(view, "datasources"), "datasource", name=src, caption=src)
        dep = add(view, "datasource-dependencies", datasource=src)
        fields = {}
        for c, d in cols[src]:
            if c not in (dim, val, other):
                continue
            typ = "nominal" if d else "quantitative"
            add(
                dep,
                "column",
                name=f"[{c}]",
                datatype="string" if d else "real",
                role="dimension" if d else "measure",
                type=typ,
            )
            inst = f"[none:{c}:nk]" if d else f"[sum:{c}:qk]"
            add(
                dep,
                "column-instance",
                column=f"[{c}]",
                derivation="None" if d else "Sum",
                name=inst,
                pivot="key",
                type=typ,
            )
            fields[c] = f"[{src}].{inst}"
        add(view, "aggregation", value="true")
        add(table, "style")
        pane = add(
            add(table, "panes"),
            "pane",
            selection_relaxation_option="selection-relaxation-allow",
        )
        add(add(pane, "view"), "breakdown", value="auto")
        mark = {
            "Scatter": "Circle",
            "Dot": "Circle",
            "Matrix": "Square",
            "Range": "GanttBar",
            "Column": "Bar",
        }.get(kind, kind)
        add(pane, "mark", **{"class": mark})
        enc = add(pane, "encodings")
        row, col = dim, val
        if kind == "Matrix":
            col = other
            add(enc, "color", column=fields[val])
        elif kind == "Scatter":
            row = other
            add(enc, "lod", column=fields[dim])
        elif kind == "Range":
            add(enc, "size", column=fields[other])
        else:
            if kind in ("Line", "Column", "Area"):
                row, col = val, dim
            if kind not in ("Area", "Line"):
                add(enc, "text", column=fields[val])
        rule = add(add(pane, "style"), "style-rule", element="mark")
        if kind != "Matrix":
            add(
                rule,
                "format",
                attr="mark-color",
                value=["#097973", "#28526b", "#cb603c", "#347d83"][i],
            )
        if kind not in ("Matrix", "Area", "Range", "Scatter", "Line"):
            add(rule, "format", attr="mark-labels-show", value="true")
        add(table, "rows").text = fields[row]
        add(table, "cols").text = fields[col]
        zone(x, y + 32, w, height - 32, name=title, show_title="false")
        add(add(points, "viewpoint", name=title), "zoom", type="entire-view")
        if interactive:
            act = add(
                actions,
                "action",
                name=f"[Action{len(actions)+1}]",
                caption="Filter by " + title,
            )
            add(act, "activation", auto_clear="true", type="on-select")
            add(act, "source", dashboard=page, type="sheet", worksheet=title)
            command = add(act, "command", command="tsc:tsl-filter")
            add(command, "param", name="special-fields", value="all")
            add(command, "param", name="target", value=page)

    # Each page leads with a decision. The small panels explain its context.
    wide = [
        (18, 153, 654, 316),
        (688, 153, 394, 548),
        (18, 483, 318, 218),
        (350, 483, 322, 218),
    ]
    focus = [
        (18, 153, 668, 300),
        (702, 153, 380, 300),
        (18, 465, 519, 236),
        (553, 465, 529, 236),
    ]
    study = [
        (18, 153, 608, 268),
        (642, 153, 440, 268),
        (18, 433, 440, 268),
        (474, 433, 608, 268),
    ]
    paired = [
        (18, 153, 568, 318),
        (602, 153, 480, 318),
        (18, 485, 568, 216),
        (602, 485, 480, 216),
    ]
    from .data_validation import missing_dates

    missing = missing_dates(db)
    sales, trips, abv, households = db.execute(
        "select sales,trips,abv,households from kpi"
    ).fetchall()[0]
    seen, champs = db.execute(
        "select sum(eligible),sum(eligible) filter(segment='Champions') from validation"
    ).fetchall()[0]
    campaigns, invitations, events = db.execute(
        "select count(*), sum(invitations), sum(redemptions) from performance where complete"
    ).fetchall()[0]
    qualified, sparse = db.execute(
        "select sum(qualified), sum(assigned-qualified) from campaign_windows where complete and lookback='90d'"
    ).fetchall()[0]
    difference, pairs, stores = db.execute(
        "select avg(combined-baseline),count(*),count(distinct store_id) from matched"
    ).fetchall()[0]
    pages = [
        (
            "Sales Overview",
            "What filled the grocery basket?",
            [
                f"${sales/1000000:.2f}M   revenue",
                f"{trips:,}   baskets",
                f"${abv:.2f}   per basket",
            ],
            "Select a month to explore its mix. The ten featured categories are fixed for the year.",
            wide,
            [
                ("Monthly sales  /  USD", "Sales", "Month", "Revenue", "Line"),
                ("Category sales  /  USD", "Sales", "Category", "Revenue"),
                ("Brand mix  /  USD", "Sales", "Brand", "Revenue", "Column"),
                ("Loyalty pricing  /  USD", "Sales", "Pricing", "Revenue", "Dot"),
            ],
        ),
        (
            "Customer Insights",
            "Who kept coming back?",
            [
                f"{households:,}   year-end households",
                f"{seen:,}   seen by September",
                f"{champs:,}   September Champions",
            ],
            "Dark cells show stronger retention. Select a segment to compare September and December labels.",
            focus,
            [
                (
                    "First shopping month × months since first trip",
                    "Cohorts",
                    "Cohort",
                    "Active",
                    "Matrix",
                    "Age",
                    False,
                ),
                ("December households", "Customer", "Segment", "Households"),
                ("December revenue  /  USD", "Customer", "Segment", "Sales", "Dot"),
                (
                    "Q4 return  /  September segments (%)",
                    "Customer",
                    "Segment",
                    "Return",
                    "Dot",
                ),
            ],
        ),
        (
            "Promotion Performance",
            "Does reach predict redemption?",
            [
                f"{campaigns:,}   complete campaigns",
                f"{invitations:,}   assignments",
                f"{events:,}   redemption events",
            ],
            "Hover over a dot or select an offer type. Placement stays independent and includes only weeks with a recorded sale.",
            wide,
            [
                (
                    "Campaign reach vs redemption rate (%)",
                    "Offers",
                    "Campaign",
                    "Rate",
                    "Scatter",
                    "Reach",
                ),
                ("Household redemption rate (%)", "Offers", "Campaign", "Rate", "Dot"),
                ("Events by offer type", "Offers", "Type", "Events", "Column"),
                (
                    "Sales per selling cell ($)",
                    "Placement",
                    "Placement",
                    "Dollars",
                    "Bar",
                    None,
                    False,
                ),
            ],
        ),
        (
            "Targeting",
            "Value and inactivity need different lists",
            [
                f"{seen//5:,}   contacts per list",
                "20%   capacity",
                "90   days after Sep 30",
            ],
            "Select a rule. The top row ranks for revenue. The bottom row reverses the ranking to find likely nonbuyers.",
            paired,
            [
                (
                    "Share of future revenue captured",
                    "Targeting",
                    "Strategy",
                    "Capture",
                ),
                (
                    "Share selected in the future top fifth",
                    "Targeting",
                    "Strategy",
                    "Precision",
                    "Dot",
                ),
                (
                    "Share selected with no return trip",
                    "Targeting",
                    "Strategy",
                    "Inactive",
                    "Dot",
                ),
                (
                    "Share of all nonbuyers reached",
                    "Targeting",
                    "Strategy",
                    "Recall",
                    "Bar",
                ),
            ],
        ),
        (
            "Campaign Audiences",
            "Who qualified before launch?",
            [
                "90   days of history",
                f"{qualified:,}   qualified assignments",
                f"{sparse:,}   sparse histories",
            ],
            "Hover for names. Each household counts once per campaign. Label changes exclude sparse histories.",
            paired,
            [
                (
                    "Assignments vs redemption rate",
                    "Launch",
                    "Audience",
                    "Response",
                    "Scatter",
                    "Assigned",
                ),
                ("Different label at year end", "Launch", "Audience", "Changed", "Dot"),
                ("Assignments by launch segment", "Launch", "Audience", "Assigned"),
                (
                    "Assignments with a redemption",
                    "Launch",
                    "Audience",
                    "Redeemers",
                    "Dot",
                ),
            ],
        ),
        (
            "Display Study",
            "Is a display worth testing?",
            [
                f"{difference:+.3f}   matched units",
                f"{pairs:,}   matched pairs",
                f"{stores:,}   matched stores",
            ],
            "Select a model. Intervals compare display plus mailer with mailer alone. Samples and weights vary across models.",
            study,
            [
                (
                    "95% intervals  /  units per selling week",
                    "Sensitivity",
                    "Model",
                    "Low",
                    "Range",
                    "Span",
                ),
                (
                    "Estimated unit difference",
                    "Sensitivity",
                    "Model",
                    "Difference",
                    "Dot",
                ),
                ("Product–store pairs", "Sensitivity", "Model", "Pairs"),
                (
                    "Clustered standard error",
                    "Sensitivity",
                    "Model",
                    "Error",
                    "Bar",
                ),
            ],
        ),
    ]
    with TemporaryDirectory() as tmp, ZipFile(
        "tableau/Retail_Analytics.twbx", "w", ZIP_DEFLATED
    ) as pack, HyperProcess(
        Telemetry.DO_NOT_SEND_USAGE_DATA_TO_TABLEAU, parameters={"log_config": ""}
    ) as h:
        folder = Path(tmp)
        (folder / "Data").mkdir()
        for name, sql in queries.items():
            extract(name, sql)
        for number, (page, heading, kpis, hint, layout, charts) in enumerate(pages, 1):
            board = add(boards, "dashboard", name=page)
            add(
                add(add(board, "style"), "style-rule", element="dashboard"),
                "format",
                attr="background-color",
                value="#f6f5f0",
            )
            add(
                board,
                "size",
                sizing_mode="fixed",
                minwidth=1100,
                maxwidth=1100,
                minheight=740,
                maxheight=740,
            )
            zones = add(board, "zones")
            points = add(
                add(windows, "window", **{"class": "dashboard"}, name=page),
                "viewpoints",
            )
            add(windows[-1], "active", id=-1)
            add(
                add(windows[-1], "device-preview"),
                "device",
                is_portrait="true",
                name="Generic Phone",
                type="Phone",
            )
            text(0, 0, 815, 54, heading, 20, "#ffffff", "#173c40")
            text(
                815,
                0,
                285,
                54,
                f"{number:02}    /    {page.upper()}",
                11,
                "#f3d7a6",
                "#173c40",
            )
            for j, kpi in enumerate(kpis):
                text(
                    18 + 358 * j,
                    65,
                    348,
                    44,
                    kpi,
                    14,
                    "#174745" if j != 2 else "#923e21",
                    "#e1f1ec" if j != 2 else "#fcebdc",
                )
            text(18, 111, 1064, 36, hint, 11, "#37575b", "#f6f5f0")
            for i, chartdef in enumerate(charts):
                chart(i, *chartdef)
            text(
                12,
                713,
                1076,
                26,
                f"Complete Journey   /   2017 panel      •      {missing} missing      •      Click again to reset      •      Header figures stay fixed",
                10,
                "#405971",
                "#f6f5f0",
            )
        # Expose dashboards only in the published tab strip.
        for ws in sheets:
            add(
                windows,
                "window",
                name=ws.get("name"),
                hidden="true",
                **{"class": "worksheet"},
            )
            cards = add(windows[-1], "cards")
            strip = add(add(cards, "edge", name="left"), "strip", size=160)
            for card in ("pages", "filters", "marks", "measures"):
                add(strip, "card", type=card)
            top = add(cards, "edge", name="top")
            for card in ("columns", "rows", "title"):
                add(add(top, "strip", size=2147483647), "card", type=card)
        for field in root.iter("column"):
            name = field.get("name", "").strip("[]")
            if name in {"Assigned", "Redeemers", "Pairs", "Households"}:
                field.set("default-format", "n#,##0")
            elif name in {
                "Capture",
                "Precision",
                "Inactive",
                "Recall",
                "Response",
                "Changed",
            }:
                field.set("default-format", 'n0.00"%"')
            elif name in {"Difference", "Low", "High"}:
                field.set("default-format", "n0.0000")
        E.indent(root)
        pack.writestr(
            "Retail_Analytics.twb",
            E.tostring(root, encoding="utf-8", xml_declaration=True),
        )


if __name__ == "__main__":
    main()
