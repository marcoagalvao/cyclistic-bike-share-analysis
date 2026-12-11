"""Run the DuckDB SQL pipeline: raw CSVs -> clean Parquet + quality log + marts.

python -m cyclistic.pipeline            # from the repo root, with src/ on the path
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path

import duckdb
import pandas as pd

from cyclistic import config


def run_sql_steps(con: duckdb.DuckDBPyConnection, steps: list[str], sql_dir: Path = config.SQL_DIR) -> None:
    """Execute the given SQL files, in order, on an open connection."""
    for name in steps:
        con.execute((sql_dir / name).read_text(encoding="utf-8"))


def build(con: duckdb.DuckDBPyConnection, raw_glob: str | Path) -> None:
    """Load the raw CSVs and create every table of the pipeline."""
    con.execute("SET VARIABLE raw_glob = ?", [Path(raw_glob).as_posix()])
    run_sql_steps(con, config.SQL_STEPS)


def check_reconciliation(con: duckdb.DuckDBPyConnection) -> dict:
    """Raw rows must equal removed + clean rows, and the log must match."""
    summary = con.execute("SELECT * FROM pipeline_summary").df().iloc[0].to_dict()
    logged = con.execute("SELECT sum(rows_affected) FROM quality_log WHERE action = 'removed'").fetchone()[0]
    clean = con.execute("SELECT count(*) FROM trips_clean").fetchone()[0]
    if summary["raw_rows"] != summary["removed_rows"] + summary["clean_rows"]:
        raise AssertionError("raw rows != removed + clean rows")
    if logged != summary["removed_rows"] or clean != summary["clean_rows"]:
        raise AssertionError("quality log does not reconcile with the clean table")
    return summary


def export(con: duckdb.DuckDBPyConnection, processed_dir: Path, marts_dir: Path) -> None:
    """Write the clean table and the marts to Parquet."""
    processed_dir.mkdir(parents=True, exist_ok=True)
    marts_dir.mkdir(parents=True, exist_ok=True)
    clean_path = (processed_dir / "trips_clean.parquet").as_posix()
    con.execute(f"COPY trips_clean TO '{clean_path}' (FORMAT parquet, COMPRESSION zstd)")
    for table in config.MART_TABLES:
        path = (marts_dir / f"{table}.parquet").as_posix()
        con.execute(f"COPY {table} TO '{path}' (FORMAT parquet, COMPRESSION zstd)")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build the clean trips table and the marts.")
    parser.add_argument("--raw-glob", default=str(config.RAW_GLOB))
    parser.add_argument("--processed-dir", type=Path, default=config.PROCESSED_DIR)
    parser.add_argument("--marts-dir", type=Path, default=config.MARTS_DIR)
    args = parser.parse_args(argv)

    start = time.perf_counter()
    con = duckdb.connect()
    build(con, args.raw_glob)
    summary = check_reconciliation(con)
    export(con, args.processed_dir, args.marts_dir)

    with pd.option_context("display.max_colwidth", 60, "display.width", 140):
        print(con.execute("SELECT step, rule, action, rows_affected FROM quality_log").df().to_string(index=False))
    print(
        f"\nraw={summary['raw_rows']:,}  removed={summary['removed_rows']:,}  "
        f"clean={summary['clean_rows']:,}  ({summary['first_month']}..{summary['last_month']})"
        f"  in {time.perf_counter() - start:.0f}s"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
