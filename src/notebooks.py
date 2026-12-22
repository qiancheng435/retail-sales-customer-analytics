import nbformat as nb
from nbclient import NotebookClient
from pathlib import Path

analyses = [
    (
        "01_quality",
        "What would distort the KPIs?",
        [
            ("Check basket identity and price exceptions", "from checks"),
            (
                "Quantify gasoline and missing descriptions",
                "select coalesce(product_type,'Missing') as description,count(*) n,sum(rev) sales from fact_transactions where units is null group by 1",
            ),
            (
                "Keep conflicting placements separate",
                "from coverage order by conflicting desc limit 8",
            ),
        ],
    ),
    (
        "02_sales",
        "Where should merchants investigate?",
        [
            ("Reconcile annual totals", "from kpi"),
            ("Compare only covered months", "from monthly where complete"),
            ("Attribute the May change", "from growth limit 10"),
            (
                "Check joint counts before comparing lift",
                "from pairs order by lift desc limit 8",
            ),
        ],
    ),
    (
        "03_households",
        "Will year-to-date value persist?",
        [
            ("Profile the year-end population", "from profiles"),
            (
                "Re-score at September and compare Q4 spend including zeros",
                "from validation",
            ),
            (
                "Inspect cohort sizes before comparing rates",
                "select * from retention where age_months=3",
            ),
        ],
    ),
    (
        "04_promotions",
        "Which offers warrant a trial?",
        [
            ("Separate calendar truncation", "from by_type"),
            (
                "Check denominators by campaign",
                "from performance where complete order by reach desc",
            ),
            ("Compare only selling cells", "from exposure"),
            ("Hold product and store fixed", "from paired"),
        ],
    ),
]
for name, title, sections in analyses:
    cells = [
        nb.v4.new_markdown_cell("# " + title),
        nb.v4.new_code_cell("""import duckdb
from pathlib import Path
root = Path.cwd()
if root.name == 'notebooks':
    root = root.parent
con = duckdb.connect(str(root / 'data/local.duckdb'), read_only=True)
def query(sql):
    return con.sql(sql).df()"""),
    ]
    for question, query in sections:
        cells.extend(
            [
                nb.v4.new_markdown_cell("## " + question),
                nb.v4.new_code_cell(f'query("{query}")'),
            ]
        )
    cells.append(nb.v4.new_code_cell("con.close()"))
    book = nb.v4.new_notebook(cells=cells)
    NotebookClient(book, kernel_name="python3", timeout=120).execute()
    nb.write(book, f"notebooks/{name}.ipynb")
