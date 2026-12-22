"""Build a portable Tableau workbook from anonymous aggregate extracts."""

from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from tempfile import TemporaryDirectory
import duckdb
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
        lower as "Low",upper as "High" from 'reports/specifications.csv'""",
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
    return E.SubElement(p, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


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
        assert round(sum(r[-2] for r in rows), 2) == 4596039.58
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
        sources, "datasource", inline="true", name=name, caption=name, version="18.1"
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


def chart(i, label, src, dim, val, kind="Bar", interactive=True):
    x = 14 + i % 2 * 543
    y = 96 + i // 2 * 309
    text(x, y, 529, 35, label, 12, "#153754", "#ffffff")
    title = label.split("  ")[0]
    ws = add(sheets, "worksheet", name=title)
    table = add(ws, "table")
    view = add(table, "view")
    add(add(view, "datasources"), "datasource", name=src, caption=src)
    dep = add(view, "datasource-dependencies", datasource=src)
    fields = {}
    for c, d in cols[src]:
        if c not in (dim, val, "Age" if kind == "Square" else ""):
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
    add(pane, "mark", **{"class": kind})
    enc = add(pane, "encodings")
    if kind == "Square":
        add(enc, "color", column=fields[val])
    elif kind == "Bar":
        add(enc, "text", column=fields[val])
    rule = add(add(pane, "style"), "style-rule", element="mark")
    if kind != "Square":
        add(
            rule,
            "format",
            attr="color",
            value=["#087f82", "#214b72", "#cc601f", "#087f82"][i],
        )
    if kind == "Bar":
        add(rule, "format", attr="mark-labels-show", value="true")
    add(table, "rows").text = fields[val if kind == "Line" else dim]
    add(table, "cols").text = fields[
        dim if kind == "Line" else "Age" if kind == "Square" else val
    ]
    zone(x, y + 35, 529, 262, name=title, show_title="false")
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


pages = [
    (
        "Sales Overview",
        "01    SALES    /    $4.60M revenue     •     155,848 baskets     •     $29.49 average basket",
        "Select a month or bar to filter the other charts. Click again to clear. Annual totals above stay fixed.",
        [
            ("Monthly revenue  /  USD", "Sales", "Month", "Revenue", "Line"),
            (
                "Category mix  /  USD · annual top 10 + remainder",
                "Sales",
                "Category",
                "Revenue",
            ),
            ("Brand class  /  USD", "Sales", "Brand", "Revenue"),
            ("Loyalty pricing  /  USD", "Sales", "Pricing", "Revenue"),
        ],
    ),
    (
        "Customer Insights",
        "02    HOUSEHOLDS    /    2,469 year-end households     •     2,446 eligible in September",
        "Select a segment to compare the same label across scoring dates. The cohort matrix stays independent.",
        [
            ("Households  /  December RFM", "Customer", "Segment", "Households"),
            ("Segment revenue  /  USD · December RFM", "Customer", "Segment", "Sales"),
            ("Q4 purchase rate  /  % · September RFM", "Customer", "Segment", "Return"),
            (
                "Retention  /  first month × elapsed months · darker = higher",
                "Cohorts",
                "Cohort",
                "Active",
                "Square",
                False,
            ),
        ],
    ),
    (
        "Promotion Performance",
        "03    PROMOTIONS    /    19 full campaigns     •     2,001 redemption events",
        "Select a type or campaign to filter campaign charts. Placement uses selling weeks only and stays independent.",
        [
            ("Redemptions  /  events by campaign type", "Offers", "Type", "Events"),
            ("Campaign reach  /  assigned households", "Offers", "Campaign", "Reach"),
            (
                "Redemption rate  /  % of assigned households",
                "Offers",
                "Campaign",
                "Rate",
            ),
            (
                "Placement  /  USD per selling product–store–week",
                "Placement",
                "Placement",
                "Dollars",
                "Bar",
                False,
            ),
        ],
    ),
    (
        "Targeting",
        "04    TARGETING    /    Sep 30     •     489 of 2,446 households     •     Next 90 days",
        "Select a rule to compare two separate lists at 20% capacity. Top row targets value. Bottom row targets inactivity.",
        [
            (
                "Revenue captured  /  % of future sales",
                "Targeting",
                "Strategy",
                "Capture",
            ),
            (
                "Value precision  /  % selected in future top fifth",
                "Targeting",
                "Strategy",
                "Precision",
            ),
            (
                "Inactivity precision  /  % selected with no trip",
                "Targeting",
                "Strategy",
                "Inactive",
            ),
            (
                "Inactivity recall  /  % of all nonbuyers reached",
                "Targeting",
                "Strategy",
                "Recall",
            ),
        ],
    ),
    (
        "Campaign Audiences",
        "05    PRE-LAUNCH RFM    /    90-day history     •     5,657 assignments     •     19 campaigns",
        "Select a launch segment. Each household counts once per campaign. Annual comparison excludes 406 sparse histories.",
        [
            ("Assigned  /  household–campaign pairs", "Launch", "Audience", "Assigned"),
            (
                "Redeemed  /  pairs with at least one redemption",
                "Launch",
                "Audience",
                "Redeemers",
            ),
            (
                "Response  /  % of assignments redeemed",
                "Launch",
                "Audience",
                "Response",
            ),
            (
                "Label changed  /  % eligible vs year-end RFM",
                "Launch",
                "Audience",
                "Changed",
            ),
        ],
    ),
    (
        "Display Study",
        "06    DISPLAY STUDY    /    Display + mailer vs mailer only     •     Selling weeks",
        "Select a model to inspect its 95% interval and sample. FE = fixed effects. Weights and samples vary. No causal claim.",
        [
            (
                "Unit difference  /  units per selling week",
                "Sensitivity",
                "Model",
                "Difference",
            ),
            ("Sample size  /  product–store pairs", "Sensitivity", "Model", "Pairs"),
            (
                "Lower 95% limit  /  units per selling week",
                "Sensitivity",
                "Model",
                "Low",
            ),
            (
                "Upper 95% limit  /  units per selling week",
                "Sensitivity",
                "Model",
                "High",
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
    for page, heading, hint, charts in pages:
        board = add(boards, "dashboard", name=page)
        add(
            add(add(board, "style"), "style-rule", element="dashboard"),
            "format",
            attr="background-color",
            value="#edf3f7",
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
            add(windows, "window", **{"class": "dashboard"}, name=page), "viewpoints"
        )
        add(windows[-1], "active", id=-1)
        add(
            add(windows[-1], "device-preview"),
            "device",
            is_portrait="true",
            name="Generic Phone",
            type="Phone",
        )
        text(0, 0, 1100, 52, heading, 19, "#ffffff", "#13324f")
        text(12, 56, 1076, 34, hint, 11, "#234562", "#edf3f7")
        for i, chartdef in enumerate(charts):
            chart(i, *chartdef)
        text(
            12,
            713,
            1076,
            26,
            "THE COMPLETE JOURNEY    /    2017     •     Observational panel     •     December 25 has no recorded purchases",
            10,
            "#405971",
            "#edf3f7",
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
        if name in {"Assigned", "Redeemers", "Pairs"}:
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
        "Retail_Analytics.twb", E.tostring(root, encoding="utf-8", xml_declaration=True)
    )
