from pathlib import Path
import pyreadr
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import gc


def main() -> None:
    out = Path("data/processed")
    out.mkdir(exist_ok=True)
    for f in sorted(Path("data/raw").glob("*.rd*")):
        print(f, flush=True)
        x = next(iter(pyreadr.read_r(str(f)).values()))
        if "transaction_timestamp" in x:
            x.transaction_timestamp = (
                pd.to_datetime(x.transaction_timestamp, utc=True)
                .dt.tz_convert("America/New_York")
                .dt.tz_localize(None)
            )
        for k in x:
            if k.endswith("_date"):
                x[k] = pd.to_datetime(x[k]).dt.date
        pq.write_table(
            pa.Table.from_pandas(x, preserve_index=False),
            out / (f.stem + ".parquet"),
            compression="zstd",
        )
        del x
        gc.collect()


if __name__ == "__main__":
    main()
