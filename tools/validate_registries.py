#!/usr/bin/env -S uv run
# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "pyyaml>=6.0.1",
#   "jsonschema>=4.22.0",
# ]
# ///
"""
Registry Schema, Cross-Reference Integrity & Markdown Summary Renderer.

Validates all structured registries inside a private `research_os/` directory against
the canonical JSON Schemas in `AG-agent/schemas/`, verifies foreign-key references
across Evidence, Datasets, Analyses, and Hypotheses, checks output SHA256 hashes when
present on disk, and renders `MECHANISTIC_EVIDENCE_SUMMARY.md` deterministically.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import jsonschema
import yaml


SCRIPT_DIR = Path(__file__).resolve().parent
SCHEMAS_DIR = SCRIPT_DIR.parent / "schemas"


def _load_schema(name: str) -> dict[str, Any]:
    return json.loads((SCHEMAS_DIR / name).read_text(encoding="utf-8"))


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def render_mechanistic_summary(records: list[dict[str, Any]], out_md: Path) -> None:
    lines = [
        "# Mechanistic Evidence Database — Auto-Rendered Summary",
        "",
        "> [!NOTE]",
        "> **Do not hand-edit this file.** It is deterministically rendered from `mechanistic_evidence_db.jsonl` by `AG-agent/tools/validate_registries.py`.",
        "",
        "| ID | Source & Status | System & Cell Type | Perturbation & Stimulus | Assay & Level | Observed Result | Evidence Tier & Causality |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for rec in records:
        src = rec["source"]
        ids = [x for x in [f"PMID:{src['pmid']}" if src.get("pmid") else None, src.get("pmcid"), f"doi:{src['doi']}" if src.get("doi") else None] if x]
        src_str = f"**{src['first_author']} ({src['year']})** *{src['journal']}* (`{src['publication_status']}`)<br>{', '.join(ids)}<br>*{src['exact_location']}*"
        bs = rec["biological_system"]
        sys_str = f"{bs['species']}<br>{bs['cell_type']}<br>({bs['differentiation_or_disease_state']})"
        gp = rec["genotype_perturbation"]
        sc = rec["stimulus_conditions"]
        pert_str = f"`{gp['perturbation_type']}`: {gp['target']}<br>Stim: {sc['agent']} ({sc['concentration']}, {sc['duration']})"
        mr = rec["methods_and_readouts"]
        assay_str = f"{', '.join(mr['assays'])}<br>`[{mr['measurement_level']}]`"
        obs = rec["observed_results"]
        obs_str = f"{obs['summary']}<br>**Stats:** `{obs['effect_size_and_stats']}`"
        ia = rec["independent_assessment"]
        tier_str = f"`{ia['evidence_tier']}`<br>Causality: `{ia['causality_support']}`"
        lines.append(
            f"| `{rec['evidence_id']}` | {src_str} | {sys_str} | {pert_str} | {assay_str} | {obs_str} | {tier_str} |"
        )

    lines.append("")
    lines.append("## Detailed Independent Critiques & Confounders")
    lines.append("")
    for rec in records:
        src = rec["source"]
        ia = rec["independent_assessment"]
        gc = rec["groups_and_controls"]
        lines.append(f"### `{rec['evidence_id']}` — {src['first_author']} ({src['year']}) [{src['exact_location']}]")
        lines.append(f"- **Groups & Replication:** {gc['experimental_groups']} vs. {gc['controls']} (`{gc['biological_replicates']}`, `{gc['pairing_design']}`)")
        lines.append(f"- **Authors' Interpretation:** {rec['authors_interpretation']}")
        lines.append(f"- **Independent Assessment:** {ia['critical_interpretation']}")
        lines.append(f"- **Limitations & Confounders:** {ia['limitations_and_confounders']}")
        lines.append("")

    out_md.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate all Biomedical Research OS registries and foreign keys.")
    parser.add_argument("--research-os", required=True, help="Path to private research_os/ directory.")
    parser.add_argument("--render-summary", action="store_true", help="Render MECHANISTIC_EVIDENCE_SUMMARY.md from JSONL.")
    args = parser.parse_args()

    ros = Path(args.research_os).resolve()
    repo_root = ros.parent
    errors: list[str] = []

    required_md = ["MASTER_RESEARCH_CONTEXT.md", "DECISION_LOG.md", "OUTSTANDING_QUESTIONS.md"]
    for md in required_md:
        p = ros / md
        if not p.is_file() or p.stat().st_size < 50:
            errors.append(f"Missing or empty required markdown registry: {p}")

    # 1. Validate mechanistic_evidence_db.jsonl
    med_schema = _load_schema("mechanistic_evidence.schema.json")
    med_path = ros / "mechanistic_evidence_db.jsonl"
    evidence_ids: set[str] = set()
    med_records: list[dict[str, Any]] = []
    if not med_path.is_file():
        errors.append(f"Missing {med_path}")
    else:
        for idx, line in enumerate(med_path.read_text(encoding="utf-8").splitlines(), start=1):
            if not line.strip():
                continue
            try:
                rec = json.loads(line)
                jsonschema.validate(instance=rec, schema=med_schema)
                ev_id = rec["evidence_id"]
                if ev_id in evidence_ids:
                    errors.append(f"Duplicate evidence_id {ev_id} at line {idx}")
                evidence_ids.add(ev_id)
                med_records.append(rec)
            except Exception as exc:
                errors.append(f"mechanistic_evidence_db.jsonl line {idx} error: {exc}")

    # 2. Validate DATASET_REGISTRY.yaml
    ds_schema = _load_schema("dataset_registry.schema.json")
    ds_path = ros / "DATASET_REGISTRY.yaml"
    dataset_ids: set[str] = set()
    if not ds_path.is_file():
        errors.append(f"Missing {ds_path}")
    else:
        try:
            ds_obj = yaml.safe_load(ds_path.read_text(encoding="utf-8"))
            jsonschema.validate(instance=ds_obj, schema=ds_schema)
            for ds in ds_obj["datasets"]:
                did = ds["dataset_id"]
                if did in dataset_ids:
                    errors.append(f"Duplicate dataset_id: {did}")
                dataset_ids.add(did)
        except Exception as exc:
            errors.append(f"DATASET_REGISTRY.yaml validation error: {exc}")

    # 3. Validate ANALYSIS_REGISTRY.yaml & check output SHA256 hashes
    an_schema = _load_schema("analysis_registry.schema.json")
    an_path = ros / "ANALYSIS_REGISTRY.yaml"
    analysis_ids: set[str] = set()
    if not an_path.is_file():
        errors.append(f"Missing {an_path}")
    else:
        try:
            an_obj = yaml.safe_load(an_path.read_text(encoding="utf-8"))
            jsonschema.validate(instance=an_obj, schema=an_schema)
            for an in an_obj["analyses"]:
                aid = an["analysis_id"]
                if aid in analysis_ids:
                    errors.append(f"Duplicate analysis_id: {aid}")
                analysis_ids.add(aid)
                for did in an["input_dataset_ids"]:
                    if did not in dataset_ids:
                        errors.append(f"[{aid}] Unknown input_dataset_id '{did}' not in DATASET_REGISTRY.yaml")
                if an["execution_status"] == "verified_executed_with_vm_logs_and_sha256":
                    log_p = an.get("execution_log_path")
                    if not log_p or not (repo_root / log_p).is_file():
                        errors.append(f"[{aid}] Marked verified_executed_with_vm_logs_and_sha256 but execution_log_path '{log_p}' is missing!")
                for out in an.get("outputs") or []:
                    out_file = repo_root / out["path"]
                    if out_file.is_file():
                        actual_sha = _sha256_file(out_file)
                        if actual_sha != out["sha256"]:
                            errors.append(f"[{aid}] SHA256 mismatch on {out['path']}: expected {out['sha256']}, actual {actual_sha}")
                    else:
                        errors.append(f"[{aid}] Registered output file does not exist: {out['path']}")
        except Exception as exc:
            errors.append(f"ANALYSIS_REGISTRY.yaml validation error: {exc}")

    # 4. Validate HYPOTHESIS_REGISTRY.yaml & foreign keys
    hyp_schema = _load_schema("hypothesis_registry.schema.json")
    hyp_path = ros / "HYPOTHESIS_REGISTRY.yaml"
    hyp_ids: set[str] = set()
    if not hyp_path.is_file():
        errors.append(f"Missing {hyp_path}")
    else:
        try:
            hyp_obj = yaml.safe_load(hyp_path.read_text(encoding="utf-8"))
            jsonschema.validate(instance=hyp_obj, schema=hyp_schema)
            for h in hyp_obj["hypotheses"]:
                hid = h["id"]
                if hid in hyp_ids:
                    errors.append(f"Duplicate hypothesis id: {hid}")
                hyp_ids.add(hid)
                for eid in (h.get("supporting_evidence_ids") or []) + (h.get("contradicting_or_limiting_evidence_ids") or []):
                    if eid not in evidence_ids:
                        errors.append(f"[{hid}] References unknown evidence_id '{eid}'")
                for aid in h.get("supporting_analysis_ids") or []:
                    if aid not in analysis_ids:
                        errors.append(f"[{hid}] References unknown analysis_id '{aid}'")
        except Exception as exc:
            errors.append(f"HYPOTHESIS_REGISTRY.yaml validation error: {exc}")

    if args.render_summary and med_records and not errors:
        render_mechanistic_summary(med_records, ros / "MECHANISTIC_EVIDENCE_SUMMARY.md")

    status = "PASS" if not errors else "FAIL"
    print(
        f"[Registry Validator] Status: {status} | Evidence: {len(evidence_ids)} | Datasets: {len(dataset_ids)} | "
        f"Analyses: {len(analysis_ids)} | Hypotheses: {len(hyp_ids)} | Errors: {len(errors)}"
    )
    if errors:
        for e in errors:
            print(f"  * {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
