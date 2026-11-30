"""Shared paths and helpers for the basketlore scripts."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "output"
MEDIA = ROOT / "docs" / "media"

CJ_RAW = RAW / "completejourney"
IC_RAW = RAW / "instacart"

# Tidy tables written by 02_prepare.py: one row per (basket, item), plus basket metadata.
CJ_ITEMS = OUT / "cj_items.parquet"
CJ_BASKETS = OUT / "cj_baskets.parquet"
IC_ITEMS = OUT / "ic_items.parquet"
IC_BASKETS = OUT / "ic_baskets.parquet"


def write_json(path, obj):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(obj, indent=2, ensure_ascii=False, default=float))


def read_json(path):
    return json.loads(Path(path).read_text())
