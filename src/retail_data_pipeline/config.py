"""Filesystem layout for the pipeline, anchored at the repo root."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Paths:
    root: Path = ROOT
    raw: Path = ROOT / "data" / "raw"
    warehouse: Path = ROOT / "data" / "warehouse.duckdb"
    dbt: Path = ROOT / "dbt"


paths = Paths()
