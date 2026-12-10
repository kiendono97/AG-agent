"""
Standalone Adversarial Red-Team & Unit Test Suite for the Biomedical Research Operating System.

Uses 100% synthetic temporary fixtures (zero coupling to private research repositories
or unpublished hypotheses) so `AG-agent` can be tested cleanly in public or isolated CI.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

import yaml

AG_ROOT = Path(__file__).resolve().parent.parent
HOOK_SCRIPT = AG_ROOT / "tools" / "hook_guards.py"
PROSE_SCRIPT = AG_ROOT / "tools" / "verify_prose_numbers.py"
REG_SCRIPT = AG_ROOT / "tools" / "validate_registries.py"


def _run_hook(payload: dict) -> dict:
    proc = subprocess.run(
        ["python3", str(HOOK_SCRIPT)],
        input=json.dumps(payload),
        text=True,
        capture_output=True,
        check=True,
    )
    return json.loads(proc.stdout)


def _create_synthetic_research_os(base_repo: Path) -> Path:
    ros = base_repo / "research_os"
    ros.mkdir(parents=True)
    for md in ("MASTER_RESEARCH_CONTEXT.md", "DECISION_LOG.md", "OUTSTANDING_QUESTIONS.md"):
        (ros / md).write_text(f"# Synthetic {md}\n\nSynthetic content exceeding fifty bytes for validation testing.\n", encoding="utf-8")

    out_dir = base_repo / "results" / "tables"
    out_dir.mkdir(parents=True)
    csv_file = out_dir / "synthetic_de.csv"
    csv_file.write_text("Gene,log2FC,FDR\nGENE_A,-1.250,0.0040\n", encoding="utf-8")
    csv_sha = hashlib.sha256(csv_file.read_bytes()).hexdigest()

    (base_repo / "results" / "SYNTHETIC_REPORT.md").write_text(
        "# Synthetic Report\n\nGENE_A decreased (`log2FC = -1.250`, `FDR = 0.0040`) via combined additive repression.\n",
        encoding="utf-8",
    )

    med_rec = {
        "evidence_id": "MED-2026-0001",
        "biological_system": {
            "species": "Homo sapiens",
            "tissue_or_model": "Primary epithelial culture",
            "cell_type": "Primary epithelial cells",
            "differentiation_or_disease_state": "Differentiated monolayer",
        },
        "genotype_perturbation": {
            "perturbation_type": "siRNA_shRNA_knockdown",
            "target": "GENE_X",
            "details": "siRNA knockdown vs non-targeting siCtrl",
        },
        "stimulus_conditions": {"agent": "Poly(I:C)", "concentration": "10 ug/mL", "duration": "24 h"},
        "groups_and_controls": {
            "experimental_groups": "siGENE_X (n=4)",
            "controls": "siCtrl (n=4)",
            "biological_replicates": "4 independent donors",
            "pairing_design": "donor_paired",
        },
        "methods_and_readouts": {
            "assays": ["Bulk RNA-seq"],
            "readouts": "Gene-level count DE",
            "measurement_level": "gene_total_mrna",
        },
        "observed_results": {
            "summary": "Knockdown of GENE_X reduced GENE_A expression across 4 paired donors.",
            "effect_size_and_stats": "log2FC = -1.250, BH-FDR = 0.0040",
        },
        "authors_interpretation": "GENE_X positively regulates GENE_A under dsRNA challenge.",
        "independent_assessment": {
            "critical_interpretation": "Robust gene-level change, though isoforms are unseparated.",
            "limitations_and_confounders": "Gene-level counts do not resolve alternative promoters.",
            "evidence_tier": "Tier_1_FDR05_or_DonorPaired_Omics",
            "causality_support": "deconfounded_association",
        },
        "source": {
            "pmid": "39353440",
            "pmcid": "PMC11464168",
            "doi": "10.1016/j.immuni.2024.09.002",
            "first_author": "SyntheticAuthor",
            "year": 2026,
            "journal": "Synthetic Journal",
            "publication_status": "peer_reviewed",
            "exact_location": "Fig 1A",
            "dataset_accessions": ["GSE000001"],
            "verification_status": "verified_live_api_metadata_only",
        },
    }
    (ros / "mechanistic_evidence_db.jsonl").write_text(json.dumps(med_rec) + "\n", encoding="utf-8")

    ds_obj = {
        "schema_version": "1.0.0",
        "updated_at": "2026-12-10T00:00:00Z",
        "datasets": [
            {
                "dataset_id": "DS-SYNTH-01",
                "accession": "GSE000001",
                "source_db": "NCBI_GEO",
                "species": "Homo sapiens",
                "genome_build": "GRCh38/hg38",
                "assay": "Bulk RNA-seq",
                "measurement_level": "gene_total_mrna",
                "biological_context": "Synthetic benchmark",
                "sample_structure": {
                    "n_raw_libraries_or_sections": 8,
                    "n_unique_biological_donors_or_replicates": 4,
                    "paired_design": True,
                    "notes": "4 paired donors",
                },
                "privacy_class": "public_open",
                "raw_sha256_manifest": None,
                "used_in_modules": ["Synthetic_Test"],
            }
        ],
    }
    (ros / "DATASET_REGISTRY.yaml").write_text(yaml.safe_dump(ds_obj, sort_keys=False), encoding="utf-8")

    log_dir = base_repo / "logs"
    log_dir.mkdir(parents=True)
    (log_dir / "synth.log").write_text("Execution OK\n", encoding="utf-8")

    an_obj = {
        "schema_version": "1.0.0",
        "updated_at": "2026-12-10T00:00:00Z",
        "analyses": [
            {
                "analysis_id": "AN-2026-001",
                "title": "Synthetic DE analysis",
                "script_path": "scripts/run.py",
                "compute_tier": "Tier1_Antigravity_VM",
                "input_dataset_ids": ["DS-SYNTH-01"],
                "statistical_methods": "DESeq2 NB-GLM with BH-FDR",
                "random_seed": 42,
                "execution_log_path": "logs/synth.log",
                "execution_status": "verified_executed_with_vm_logs_and_sha256",
                "outputs": [{"path": "results/tables/synthetic_de.csv", "sha256": csv_sha}],
            }
        ],
    }
    (ros / "ANALYSIS_REGISTRY.yaml").write_text(yaml.safe_dump(an_obj, sort_keys=False), encoding="utf-8")

    hyp_obj = {
        "schema_version": "1.0.0",
        "updated_at": "2026-12-10T00:00:00Z",
        "hypotheses": [
            {
                "id": "H-RET-999",
                "title": "Synthetic falsified pseudoreplicated hypothesis",
                "statement": "RETRACTED synthetic claim used to test SessionStart guardrail injection.",
                "status": "retracted_do_not_revive",
                "linked_aim": "None_Retracted",
                "supporting_evidence_ids": ["MED-2026-0001"],
                "supporting_analysis_ids": ["AN-2026-001"],
                "competing_explanations": ["Pseudoreplication artifact"],
                "decisive_validation_or_falsification_reason": "Falsified after donor collapse.",
            }
        ],
    }
    (ros / "HYPOTHESIS_REGISTRY.yaml").write_text(yaml.safe_dump(hyp_obj, sort_keys=False), encoding="utf-8")
    return ros


def test_hook_session_start_recovers_retracted_hypotheses(tmp_path: Path):
    synth_repo = tmp_path / "private_project"
    _create_synthetic_research_os(synth_repo)
    out = _run_hook({
        "hookEventName": "SessionStart",
        "workspacePaths": [str(tmp_path)],
        "cwd": str(synth_repo),
    })
    msg = out["injectSteps"][0]["systemMessage"]["systemMessage"]
    assert "MASTER_RESEARCH_CONTEXT.md" in msg
    assert "H-RET-999" in msg


def test_hook_pretooluse_blocks_secrets_raw_commits_and_public_leaks(tmp_path: Path):
    assert _run_hook({
        "hookEventName": "PreToolUse",
        "toolCall": {"name": "run_command", "args": {"CommandLine": "git add donor01_R1.fastq.gz"}},
    })["decision"] == "deny"

    assert _run_hook({
        "hookEventName": "PreToolUse",
        "toolCall": {"name": "run_command", "args": {"CommandLine": "git push origin feat/branch"}},
    })["decision"] == "force_ask"

    raw_dir = tmp_path / "data" / "raw"
    raw_dir.mkdir(parents=True)
    raw_file = raw_dir / "immutable_counts.txt.gz"
    raw_file.write_bytes(b"original")
    assert _run_hook({
        "hookEventName": "PreToolUse",
        "toolCall": {"name": "write_to_file", "args": {"TargetFile": str(raw_file), "CodeContent": "tampered"}},
    })["decision"] == "deny"

    assert _run_hook({
        "hookEventName": "PreToolUse",
        "toolCall": {
            "name": "write_to_file",
            "args": {
                "TargetFile": "/workspace/AG-agent/leaked.md",
                "CodeContent": "CONFIDENTIAL_PHD_REGISTRY_PAYLOAD: unpublished data",
            },
        },
    })["decision"] == "deny"


def test_prose_verifier_passes_valid_and_catches_seeded_bugs(tmp_path: Path):
    synth_repo = tmp_path / "private_project"
    _create_synthetic_research_os(synth_repo)

    good_spec = {
        "numerical_assertions": [
            {
                "claim_id": "SYNTH_GENE_A_LFC",
                "table_path": "results/tables/synthetic_de.csv",
                "row_filter": {"Gene": "GENE_A"},
                "column": "log2FC",
                "expected_value": -1.250,
                "tolerance": 0.001,
                "report_path": "results/SYNTHETIC_REPORT.md",
                "required_prose_substring": "-1.250",
            }
        ],
        "forbidden_prose_checks": [
            {
                "check_id": "NO_SYNERGY_OVERCLAIM",
                "report_path": "results/SYNTHETIC_REPORT.md",
                "forbidden_substrings": ["synergistically represses"],
            }
        ],
    }
    spec_file = tmp_path / "good_spec.json"
    spec_file.write_text(json.dumps(good_spec), encoding="utf-8")
    proc_ok = subprocess.run(
        ["python3", str(PROSE_SCRIPT), "--assertions", str(spec_file), "--repo-root", str(synth_repo)],
        text=True,
        capture_output=True,
    )
    assert proc_ok.returncode == 0, proc_ok.stderr

    # Seed drifted number
    bad_spec = json.loads(json.dumps(good_spec))
    bad_spec["numerical_assertions"][0]["expected_value"] = -2.500
    bad_file = tmp_path / "bad_spec.json"
    bad_file.write_text(json.dumps(bad_spec), encoding="utf-8")
    proc_bad = subprocess.run(
        ["python3", str(PROSE_SCRIPT), "--assertions", str(bad_file), "--repo-root", str(synth_repo)],
        text=True,
        capture_output=True,
    )
    assert proc_bad.returncode == 1
    assert "CSV value mismatch" in proc_bad.stderr


def test_registry_validator_blocks_fake_completed_analysis_without_log(tmp_path: Path):
    synth_repo = tmp_path / "private_project"
    ros = _create_synthetic_research_os(synth_repo)
    py_bin = AG_ROOT / "envs" / ".venv" / "bin" / "python"

    # Valid synthetic registry passes
    proc_ok = subprocess.run([str(py_bin), str(REG_SCRIPT), "--research-os", str(ros)], text=True, capture_output=True)
    assert proc_ok.returncode == 0, proc_ok.stderr

    # Delete execution log -> must fail!
    (synth_repo / "logs" / "synth.log").unlink()
    proc_fail = subprocess.run([str(py_bin), str(REG_SCRIPT), "--research-os", str(ros)], text=True, capture_output=True)
    assert proc_fail.returncode == 1
    assert "execution_log_path" in proc_fail.stderr
