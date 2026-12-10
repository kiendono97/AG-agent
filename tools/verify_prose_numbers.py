#!/usr/bin/env python3
"""
Programmatic CSV-to-Prose Numerical Consistency Verifier.

Prevents transcription bugs between machine-readable result tables (.csv / .tsv)
and prose synthesis reports (.md) by evaluating structured claim assertions:
  1. Verifies that the target row & column in the ground-truth CSV/TSV equals
     `expected_value` within `tolerance`.
  2. Verifies that `required_prose_substring` appears verbatim in the target
     Markdown report (and that `forbidden_substrings`, such as retracted claims or
     unsupported "synergistically" wording, are absent).

Zero external dependencies (Python 3.12 stdlib `csv`, `json`, `math`).
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from pathlib import Path
from typing import Any


def _load_rows(table_path: Path) -> list[dict[str, str]]:
    delim = "\t" if table_path.suffix.lower() in (".tsv", ".txt") else ","
    with table_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter=delim)
        return list(reader)


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify Markdown numerical claims against ground-truth CSV/TSV outputs.")
    parser.add_argument("--assertions", required=True, help="JSON file specifying CSV-to-prose assertions.")
    parser.add_argument("--repo-root", required=True, help="Base repository directory containing CSVs and Markdown reports.")
    args = parser.parse_args()

    spec = json.loads(Path(args.assertions).read_text(encoding="utf-8"))
    root = Path(args.repo_root).resolve()

    errors: list[str] = []
    checked = 0
    table_cache: dict[Path, list[dict[str, str]]] = {}
    md_cache: dict[Path, str] = {}

    for item in spec.get("numerical_assertions", []):
        checked += 1
        cid = item["claim_id"]
        csv_p = (root / item["table_path"]).resolve()
        if not csv_p.is_file():
            errors.append(f"[{cid}] Missing table file: {item['table_path']}")
            continue
        if csv_p not in table_cache:
            table_cache[csv_p] = _load_rows(csv_p)

        row_filter: dict[str, Any] = item["row_filter"]
        matches = [
            r for r in table_cache[csv_p]
            if all(str(r.get(k, "")).strip() == str(v).strip() for k, v in row_filter.items())
        ]
        if len(matches) != 1:
            errors.append(f"[{cid}] Expected exactly 1 matching row in {item['table_path']} for {row_filter}, found {len(matches)}")
            continue

        col = item["column"]
        raw_val = matches[0].get(col)
        if raw_val is None or raw_val == "":
            errors.append(f"[{cid}] Column '{col}' missing or empty in {item['table_path']}")
            continue

        try:
            actual = float(raw_val)
        except ValueError:
            errors.append(f"[{cid}] Non-numeric value '{raw_val}' in {item['table_path']} column '{col}'")
            continue

        expected = float(item["expected_value"])
        tol = float(item.get("tolerance", 1e-3))
        if not math.isclose(actual, expected, abs_tol=tol, rel_tol=0.0):
            errors.append(
                f"[{cid}] CSV value mismatch in {item['table_path']} ({row_filter} -> {col}): expected {expected} (±{tol}), actual CSV has {actual}"
            )

        md_rel = item.get("report_path")
        req_sub = item.get("required_prose_substring")
        if md_rel and req_sub:
            md_p = (root / md_rel).resolve()
            if not md_p.is_file():
                errors.append(f"[{cid}] Missing report file: {md_rel}")
                continue
            if md_p not in md_cache:
                md_cache[md_p] = md_p.read_text(encoding="utf-8")
            if req_sub not in md_cache[md_p]:
                errors.append(
                    f"[{cid}] Required verified string '{req_sub}' not found in {md_rel}!"
                )

    for guard in spec.get("forbidden_prose_checks", []):
        checked += 1
        gid = guard["check_id"]
        md_p = (root / guard["report_path"]).resolve()
        if not md_p.is_file():
            errors.append(f"[{gid}] Missing report file: {guard['report_path']}")
            continue
        if md_p not in md_cache:
            md_cache[md_p] = md_p.read_text(encoding="utf-8")
        for bad in guard.get("forbidden_substrings", []):
            if bad.lower() in md_cache[md_p].lower():
                errors.append(f"[{gid}] Forbidden/retracted phrase '{bad}' detected in {guard['report_path']}!")

    status = "PASS" if not errors else "FAIL"
    print(f"[Prose Number & Overclaim Verifier] Checked: {checked} assertions | Errors: {len(errors)} | Status: {status}")
    if errors:
        for e in errors:
            print(f"  * {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
