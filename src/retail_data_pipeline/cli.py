"""CLI: ``retail-pipeline generate|load|run``."""

from __future__ import annotations

import argparse


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="retail-pipeline",
        description="Modern data-stack pipeline: synthetic data → DuckDB → dbt star schema",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("generate", help="write synthetic source CSVs to data/raw")
    sub.add_parser("load", help="load raw CSVs into the DuckDB warehouse")
    run_parser = sub.add_parser("run", help="generate → load → dbt build")
    run_parser.add_argument("--skip-dbt", action="store_true", help="stop after loading")

    args = parser.parse_args(argv)

    from .config import paths

    if args.command == "generate":
        from . import generate

        print(generate.generate(paths.raw))
    elif args.command == "load":
        from . import load

        print(load.load(paths.raw, paths.warehouse))
    elif args.command == "run":
        from .orchestrate import run

        run(skip_dbt=args.skip_dbt)


if __name__ == "__main__":
    main()
