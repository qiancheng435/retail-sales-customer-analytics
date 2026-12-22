from pathlib import Path
import re, json, pytest


def test_links():
    for file in Path(".").glob("**/*.md"):
        if ".venv" in file.parts:
            continue
        for path in re.findall(r"\]\(([^)]+)\)", file.read_text()):
            if not path.startswith(("https:", "#")):
                assert (file.parent / path.split("#")[0]).exists(), path


def test_public_outputs():
    for page in ["customers", "promotions", "sales"]:
        assert Path("dashboard/" + page + ".png").read_bytes().startswith(b"\x89PNG")
    for file in [
        "README.md",
        "reports/executive_summary.md",
        "dashboard/retail_dashboard.html",
    ]:
        assert "$4,596,039.58" in Path(file).read_text()
    for book in Path("notebooks").glob("*.ipynb"):
        for cell in json.loads(book.read_text())["cells"]:
            if cell["cell_type"] == "code":
                assert cell["execution_count"] and all(
                    o["output_type"] != "error" for o in cell["outputs"]
                )


@pytest.fixture(scope="module")
def db():
    import duckdb

    if not Path("data/local.duckdb").exists():
        pytest.skip("Run make all for integration checks")
    return duckdb.connect("data/local.duckdb", read_only=True)


def test_source(db):
    for name, fields in json.loads(Path("tests/schema.json").read_text()).items():
        assert [list(r[:2]) for r in db.sql("describe " + name).fetchall()] == fields


def test_financials(db):
    row = db.sql(
        "select round(sum(sales_value),2),count(distinct basket_id),count(distinct household_id),count(*) from transactions"
    ).fetchall()[0]
    assert row == (4596039.58, 155848, 2469, 1469307)
    for name in ["fact_transactions", "observed"]:
        assert (
            db.sql(
                f"select sum(rev)::double,count(distinct basket_id),count(distinct household_id),count(*) from {name}"
            ).fetchall()[0]
            == row
        )
    assert (
        db.sql("select sales::double,trips,households from kpi").fetchall()[0]
        == row[:3]
    )
    assert f"${row[0]:,.2f}" in Path("dashboard/retail_dashboard.html").read_text()


@pytest.mark.parametrize(
    "query",
    [
        "select baskets=signatures and invalid_qty=8869 from checks",
        "select count(*)=20940529 and countif(display_location not in ('0','1','2','3','4','5','6','7','9','A') or mailer_location not in ('0','A','C','D','F','H','J','L','P','X','Z'))=0 from promotions",
        "select count(*)=12785 and max(n)=2 from promo_keys",
        "select count(*)=4836 from transactions anti join products using(product_id)",
        "select count(*)=16 from coupons anti join products using(product_id)",
        "select count(*)=0 from promotions anti join dim_store using(store_id)",
        "select count(*)=0 from promotions anti join products using(product_id)",
        "select count(*)=6589 and sum(events)=2102 from assignments",
        "select count(*)=0 from coupon_redemptions join dim_campaign using(campaign_id) where redemption_date not between start_date and end_date",
        "select count(distinct household_id)=2469 and count(segment)=count(*) and count(*)=2469 from rfm",
        "select abs(sum(contribution)-1)<1e-8 and sum(sales)=4596039.58 from profiles",
        "select sum(eligible)=2446 and sum(buyers)=2305 from validation",
        "select count(*)=78 and max(cohort+age_months)=12 from retention",
        "select count(*)=10950 and round(avg(combined-baseline),3)=0.078 from matched",
    ]
    + [
        f"select bool_and(rate between 0 and 1) from {n}"
        for n in ["performance", "retention", "validation", "by_type", "by_segment"]
    ]
    + [
        f"select count(*)=count(distinct {key}) from {name}"
        for name, key in [
            ("dim_household", "household_id"),
            ("dim_campaign", "campaign_id"),
            ("dim_product", "product_id"),
            ("dim_store", "store_id"),
            ("dim_date", "day_id"),
            ("baskets", "basket_id"),
            ("campaigns", "(campaign_id,household_id)"),
            ("placements", "(product_id,store_id,week)"),
        ]
    ],
)
def test_contract(db, query):
    assert db.sql(query).fetchall() == [(True,)]


def test_pair_fixture():
    """Synthetic baskets exercise the production association SQL in CI."""
    import duckdb

    con = duckdb.connect()
    con.execute("""create table fact_transactions as select * from (values
    (1,'A'),(1,'A'),(1,'B'),(2,'A'),(3,'C'),(4,'C')) t(basket_id,category);
    create table kpi as select 4 trips;""")
    sql = Path("sql/03_sales.sql").read_text()
    con.execute(sql[sql.index("create or replace table presence") :])
    assert con.sql(
        "select joint,support,confidence,lift from pairs where antecedent='A'"
    ).fetchall() == [(1, 0.25, 0.5, 2)]
    con.close()


def test_cohort_fixture():
    """Synthetic gap verifies that elapsed and unobserved months differ."""
    import duckdb

    con = duckdb.connect()
    con.execute(
        """create table baskets as select * from (values
    (1,1,date '2017-10-01'),(1,2,date '2017-12-02'),(2,3,date '2017-10-05')) t(household_id,basket_id,dt)"""
    )
    con.execute(Path("sql/05_retention.sql").read_text())
    assert con.sql("select rate from retention order by age_months").fetchall() == [
        (1,),
        (0,),
        (0.5,),
    ]
    con.close()
