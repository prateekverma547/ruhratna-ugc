#!/usr/bin/env python3
"""Append UGC review rows to reviews.csv.

Usable as a library (`from csv_writer import append_review`) or as a CLI
that reads a JSON object from --json, --json-file, or stdin.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

FIELDNAMES = [
    "review_content",
    "review_score",
    "date",
    "product_id",
    "product_sku",
    "display_name",
    "email",
    "order_id",
    "media",
]

PROJECT_DIR = Path(__file__).resolve().parent
DEFAULT_CSV = PROJECT_DIR / "reviews.csv"


def _media_to_url(media: str) -> str:
    """Turn an image filename into a full public WordPress uploads URL.

    Drops any directory portion, swaps the extension for `.webp`, and
    prepends REVIEW_BASE_URL (loaded from the project `.env`).
    """
    if not media:
        return ""
    load_dotenv(PROJECT_DIR / ".env")
    base = os.environ.get("REVIEW_BASE_URL", "").strip().rstrip("/")
    if not base:
        raise SystemExit(
            "REVIEW_BASE_URL is not set. Add it to .env "
            "(see .env.example) before writing review rows."
        )
    stem = Path(media).stem
    return f"{base}/{stem}.webp"


def append_review(csv_path: Path = DEFAULT_CSV, **fields) -> Path:
    """Append a single row. Missing fields default to empty string.

    Creates the file with a header row on first write.
    """
    csv_path = Path(csv_path)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    is_new = not csv_path.exists()
    row = {k: fields.get(k, "") for k in FIELDNAMES}
    row["media"] = _media_to_url(row["media"])
    with csv_path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        if is_new:
            writer.writeheader()
        writer.writerow(row)
    return csv_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Append a review row to reviews.csv")
    src = parser.add_mutually_exclusive_group()
    src.add_argument("--json", help="JSON string with review fields")
    src.add_argument("--json-file", help="Path to a JSON file with review fields")
    parser.add_argument(
        "--csv",
        default=str(DEFAULT_CSV),
        help=f"Target CSV file (default: {DEFAULT_CSV.name})",
    )
    args = parser.parse_args()

    if args.json:
        data = json.loads(args.json)
    elif args.json_file:
        data = json.loads(Path(args.json_file).read_text(encoding="utf-8"))
    else:
        raw = sys.stdin.read()
        if not raw.strip():
            parser.error("No input — pass --json, --json-file, or pipe JSON on stdin.")
        data = json.loads(raw)

    if not isinstance(data, dict):
        parser.error("Input JSON must be an object of review fields.")

    out = append_review(csv_path=Path(args.csv), **data)
    print(f"Appended 1 row -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
