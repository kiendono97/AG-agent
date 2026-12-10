# `AG-agent` — Antigravity Biomedical Research Operating System Plugin

A persistent, reproducible, evidence-driven **Biomedical Research Operating System** packaged as a native **Google Antigravity** plugin (`plugin.json`). Built to support rigorous PhD-level research across molecular immunology, epithelial/dermatological biology, innate immune & cellular stress signaling, cis-regulatory epigenomics, and computational transcriptomics.

> **Security & Privacy Invariant:** `AG-agent` is a **100% generic, zero-secret engine repository**. It contains **no** unpublished experimental findings, confidential hypotheses, clinical/patient identifiers, or credentials. Project-specific research memory (`research_os/`) lives exclusively inside private research repositories connected to the workspace.

---

## Architecture Overview

1. **Constitutional Governance (`rules/AGENTS.md` & `hooks.json`):**
   - [`rules/AGENTS.md`](./rules/AGENTS.md) (`< 8 KB`): Enforces mandatory pre-task context recovery, zero citation/execution fabrication, 9-field primary mechanistic extraction, donor-level anti-pseudoreplication (`donor_uid`), formal interaction testing before "synergy" claims, two-axis evidence tagging, and post-task staged continuity proposals.
   - [`hooks.json`](./hooks.json) + [`tools/hook_guards.py`](./tools/hook_guards.py):
     - `SessionStart`: Automatically discovers mounted private `research_os/` directories and injects a turn-0 context snapshot including `retracted_do_not_revive` hypothesis guardrails.
     - `PreToolUse`: Blocks raw sequencing/expression data (`*.fastq.gz`, `*.bam`, `*.h5ad`) and secret commits, prevents overwriting `data/raw/`, blocks confidential markers from entering public repos, and prompts (`force_ask`) before `git push`, external GitHub writes, or workflow dispatches.

2. **38 Curated, Non-Overlapping Agent Skills (`skills/`):**
   - **26 Vendored Google DeepMind Science Skills (`Apache-2.0` / `CC-BY-4.0`, pinned commit `370f8f33e5bb`):** `pubmed_database`, `literature_search_europepmc`, `literature_search_biorxiv`, `literature_search_openalex`, `clinical_trials_database`, `ensembl_database`, `ncbi_sequence_fetch`, `gtex_database`, `encode_ccres_database`, `jaspar_database`, `unibind_database`, `ucsc_conservation_and_tfbs`, `embl_ebi_ols`, `alphagenome_single_variant_analysis`, `alphagenome_variant_impact_score`, `uniprot_database`, `human_protein_atlas_database`, `reactome_database`, `quickgo_database`, `string_database`, `opentargets_database`, `interpro_database`, `alphafold_database_fetch_and_analyze`, `uv`, `credentials`, and `workflow_skill_creator`.
   - **12 Forensic-Hardened Custom Biomedical Skills (adapted from `MIT` upstreams tracked in [`UPSTREAM_PROVENANCE.json`](./UPSTREAM_PROVENANCE.json)):**
     - `research-context-continuity`
     - `literature-discovery-monitor`
     - `mechanistic-evidence-extractor`
     - `citation-claim-verifier`
     - `novelty-contradiction-auditor`
     - `bio-compute-engine` (local runner for `kiendono97/bioinformatics-compute-engine`)
     - `scrna-pseudobulk-rigor`
     - `spatial-compartment-rigor`
     - `isoform-cisreg-epigenomics`
     - `biostatistics-qc-audit`
     - `wetlab-experimental-design`
     - `independent-forensic-reviewer`

3. **Deterministic Schemas & Verification CLI Suite (`schemas/` & `tools/`):**
   - [`tools/validate_registries.py`](./tools/validate_registries.py): Validates `mechanistic_evidence_db.jsonl`, `DATASET_REGISTRY.yaml`, `HYPOTHESIS_REGISTRY.yaml`, and `ANALYSIS_REGISTRY.yaml` against JSON Schemas, checks foreign keys & output SHA256 hashes, and renders `MECHANISTIC_EVIDENCE_SUMMARY.md`.
   - [`tools/verify_citations.py`](./tools/verify_citations.py): Live verification of `PMID`, `PMCID`, and `DOI` identifiers against NCBI Entrez, Europe PMC, and CrossRef APIs with retraction & preprint detection.
   - [`tools/verify_prose_numbers.py`](./tools/verify_prose_numbers.py): Asserts numerical identity between machine-readable `.csv`/`.tsv` tables and Markdown reports.
   - [`tools/literature_monitor.py`](./tools/literature_monitor.py) & [`tools/stage_continuity_update.py`](./tools/stage_continuity_update.py): Automated PubMed watchlist monitoring and staged registry delta generation.

4. **Multi-Agent Contracts & Reproducible Compute Environments (`workflows/` & `envs/`):**
   - [`workflows/SUBAGENT_CONTRACTS.md`](./workflows/SUBAGENT_CONTRACTS.md) & [`workflows/RESEARCH_WORKFLOWS.md`](./workflows/RESEARCH_WORKFLOWS.md): 7 specialized subagents (including a blinded read-only `research` `independent-verifier` veto gate) and 6 standardized workflows (`WF-01`–`WF-06`).
   - [`envs/setup_envs.sh`](./envs/setup_envs.sh): Locks Python 3.12 (`pyproject.toml` + `uv.lock`) and R / Bioconductor (`micromamba-r-bioc.yaml` + `micromamba-r-bioc.explicit.lock`), mirrored for Tier-3 HPC in [`envs/Dockerfile.compbio`](./envs/Dockerfile.compbio).

---

## Quick Start in Antigravity

Register `AG-agent` inside any private research repository via `.agents/plugins.json`:

```json
{
  "entries": [
    {
      "path": "..",
      "include_only": ["AG-agent"]
    }
  ]
}
```

Bootstrap computational environments:

```bash
./envs/setup_envs.sh
```

## License & Provenance

Licensed under **Apache License 2.0** ([`LICENSE`](./LICENSE)). See [`UPSTREAM_PROVENANCE.json`](./UPSTREAM_PROVENANCE.json), [`THIRD_PARTY_NOTICES.md`](./THIRD_PARTY_NOTICES.md), and [`GDM_SKILL_LICENSES.md`](./GDM_SKILL_LICENSES.md) for upstream commit SHAs and attribution notices.