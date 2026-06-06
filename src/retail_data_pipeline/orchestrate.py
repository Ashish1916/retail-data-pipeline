"""Orchestrate the pipeline: generate → load → ``dbt build`` (models + tests).

A thin, dependency-light orchestrator. In production you'd swap this for Airflow or
Dagster; the stage boundaries (extract → load → transform+test) stay the same.
"""

from __future__ import annotations

import os
import subprocess

from . import generate as gen
from . import load as ld
from .config import paths


def dbt_build() -> None:
    """Run ``dbt build`` against the DuckDB warehouse (runs models then tests)."""
    env = {**os.environ, "WAREHOUSE_DB": str(paths.warehouse)}
    cmd = [
        "dbt",
        "build",
        "--project-dir",
        str(paths.dbt),
        "--profiles-dir",
        str(paths.dbt),
    ]
    result = subprocess.run(cmd, cwd=paths.root, env=env, check=False)
    if result.returncode != 0:
        raise SystemExit(result.returncode)


def run(*, skip_dbt: bool = False) -> None:
    print("→ generating synthetic source data")
    print(f"  {gen.generate(paths.raw)}")

    print("→ loading into DuckDB raw schema")
    print(f"  {ld.load(paths.raw, paths.warehouse)}")

    if skip_dbt:
        print("→ skipping dbt (use without --skip-dbt to transform + test)")
        return

    print("→ dbt build (staging → marts, then data-quality tests)")
    dbt_build()
    print("✓ pipeline complete")
