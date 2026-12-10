#!/usr/bin/env python3
"""
Staged Continuity Update Generator (Operating Instruction §9).

Creates a structured post-task delta proposal in `<research_os>/staging/` that cleanly
separates Verified Findings (backed by execution logs/SHA256 or verified PMIDs/DOIs),
Preliminary Interpretations, and Pending Work before any canonical registry mutation.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a staged Research OS continuity update proposal.")
    parser.add_argument("--research-os", required=True, help="Path to private research_os/ directory.")
    parser.add_argument("--slug", required=True, help="Short hyphenated task slug.")
    parser.add_argument("--payload-json", required=True, help="Path to JSON payload containing verified/preliminary/pending items.")
    args = parser.parse_args()

    ros = Path(args.research_os).resolve()
    staging = ros / "staging"
    staging.mkdir(parents=True, exist_ok=True)

    payload = json.loads(Path(args.payload_json).read_text(encoding="utf-8"))
    ts = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d_%H%M%S")
    out_file = staging / f"update_{ts}_{args.slug}.md"

    lines = [
        f"# Staged Research Continuity Proposal — `{args.slug}`",
        "",
        f"- **Generated (UTC):** `{ts}`",
        f"- **Approval Gate:** `PENDING_RESEARCHER_APPROVAL` (Review before promoting to canonical `research_os/` registries)",
        "",
        "---",
        "",
        "## 1. Verified Findings (Backed by Live-Verified Citations or Logged Executions + SHA256)",
        "",
    ]
    for item in payload.get("verified_findings", []):
        lines.append(f"- {item}")

    lines.extend([
        "",
        "## 2. Preliminary Interpretations & Working Hypotheses (Caveated / Pending Validation)",
        "",
    ])
    for item in payload.get("preliminary_interpretations", []):
        lines.append(f"- {item}")

    lines.extend([
        "",
        "## 3. Proposed Registry Mutations",
        "",
    ])
    for reg_name, changes in (payload.get("registry_updates") or {}).items():
        lines.append(f"### `{reg_name}`")
        for ch in changes:
            lines.append(f"- {ch}")
        lines.append("")

    lines.extend([
        "## 4. Pending Work & Updated Outstanding Questions",
        "",
    ])
    for item in payload.get("pending_work", []):
        lines.append(f"- {item}")
    lines.append("")

    out_file.write_text("\n".join(lines), encoding="utf-8")
    print(f"[Continuity Stager] Wrote staged proposal: {out_file}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
