from pathlib import Path
import duckdb


def main() -> None:
    db = duckdb.connect(
        "data/local.duckdb", config={"threads": 4, "memory_limit": "3GB"}
    )
    db.execute("set preserve_insertion_order=false")
    Path("data/exports").mkdir(exist_ok=True)
    for f in Path("data/processed").glob("*.parquet"):
        db.execute(f"create or replace view {f.stem} as from '{f}'")
    for f in sorted(Path("sql").glob("*.sql")):
        print(f, flush=True)
        db.execute(f.read_text())
        for name in f.read_text().splitlines()[0][3:].split():
            db.execute(f"copy {name} to 'data/exports/{name}.csv' (header)")


if __name__ == "__main__":
    main()
