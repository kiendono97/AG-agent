# Specialized Biomedical Research Subagent Contracts

This specification defines the 7 specialized research subagent roles for Antigravity (`invoke_subagent`, `Workspace: "inherit"`, `Model: "inherit"`).

> [!IMPORTANT]
> **Concurrency Invariant:** Because Antigravity remote sandboxes run subagents with `Workspace: "inherit"`, parallel write-capable subagents (`TypeName: "self"`) MUST write to distinct task-scoped files under `research_os/staging/<agent_role>_<task_id>.md` or `logs/<task_id>/` and never mutate the same canonical registry file simultaneously.

---

## 1. `literature-scout` (Literature Discovery & Monitoring Agent)
- **Subagent Type:** `self`
- **Skills Activated:** `literature-discovery-monitor`, `pubmed_database`, `literature_search_europepmc`, `literature_search_biorxiv`, `literature_search_openalex`, `clinical_trials_database`
- **Input Contract:** Biological query terms, date window, target gene/isoform synonyms, existing `mechanistic_evidence_db.jsonl` path.
- **Output Contract:** Deduplicated JSON/Markdown table of candidate publications with live-resolved `PMID`, `PMCID`, `DOI`, `publication_status` (`peer_reviewed` vs `reviewed_preprint` vs `preprint`), `open_access_fulltext_available` boolean, and linked omics accessions (`GSE*`, `PRJNA*`).
- **Hard Boundary:** Zero unverified citations; never transmit unpublished experimental measurements in external API queries.

## 2. `mechanistic-curator` (9-Field Mechanistic Evidence Extraction Agent)
- **Subagent Type:** `self`
- **Skills Activated:** `mechanistic-evidence-extractor`, `citation-claim-verifier`
- **Input Contract:** Verified `PMID`/`PMCID`/`DOI` list + open-access PMC BioC XML / uploaded PDF.
- **Output Contract:** Schema-valid JSONL records staged for `mechanistic_evidence_db.jsonl` capturing all 9 mandatory fields (species/cell type, genotype/perturbation, stimulus/dose/duration, groups/controls/`n`, assay/measurement level, quantitative result, authors' interpretation, independent critique/confounders, exact Figure/Table location).
- **Hard Boundary:** If full text is paywalled/unavailable, mark quantitative parameters `UNVERIFIED_UNAVAILABLE_DETAIL` rather than inferring from abstracts.

## 3. `novelty-assessor` (Novelty & Competing-Hypothesis Auditor)
- **Subagent Type:** `self`
- **Skills Activated:** `novelty-contradiction-auditor`, `research-context-continuity`
- **Input Contract:** Candidate hypothesis statement + `HYPOTHESIS_REGISTRY.yaml` + `mechanistic_evidence_db.jsonl`.
- **Output Contract:** Structured Novelty & Contradiction Matrix distinguishing (a) prior art in other species/cell types (e.g., mouse MEFs, cancer lines, serum biomarkers), (b) contradictory primary studies, (c) retracted internal claims (`H-RET-*`), and (d) at least two competing mechanistic explanations.

## 4. `compbio-analyst` (Reproducible Computational Biology Execution Agent)
- **Subagent Type:** `self`
- **Skills Activated:** `bio-compute-engine`, `scrna-pseudobulk-rigor`, `spatial-compartment-rigor`, `isoform-cisreg-epigenomics`, `biostatistics-qc-audit`
- **Input Contract:** Registered `dataset_id`s from `DATASET_REGISTRY.yaml`, curated sample metadata (`donor_uid`, pairing, batch), pre-specified statistical model & seed (`42`).
- **Output Contract:** Machine-readable `.csv`/`.tsv` tables, QC plots, timestamped execution log (`logs/<analysis_id>.log`), runtime manifest (`sessionInfo()` + `uv pip freeze`), SHA256 output hashes, and staged `ANALYSIS_REGISTRY.yaml` entry.
- **Hard Boundary:** Never overwrite `data/raw/`; never infer missing sample labels; never treat technical sections/repeat biopsies/single cells as independent biological donors.

## 5. `experimental-architect` (Wet-Lab Validation & Power Designer)
- **Subagent Type:** `self`
- **Skills Activated:** `wetlab-experimental-design`, `ncbi_sequence_fetch`, `ensembl_database`, `biostatistics-qc-audit`
- **Input Contract:** Target Specific Aim (`H-AIM-*`), computational effect-size estimates, RefSeq/Ensembl transcript sequences.
- **Output Contract:** Primary cell / 3D organotypic protocol specifying biological donor replication (`n_donors`), randomized complete block layout, differentiation-decoupling controls (post-differentiation inducible knockdown + invariant `FLG/KRT10` baseline gate), exon-junction primer coordinates, and intracellular lysate vs. conditioned-supernatant fractionation controls.

## 6. `scientific-scribe` (Evidence-Tiered Scientific Writing Agent)
- **Subagent Type:** `self`
- **Skills Activated:** `research-context-continuity`, `citation-claim-verifier`, `biostatistics-qc-audit`
- **Input Contract:** Verified `ANALYSIS_REGISTRY.yaml` outputs + `mechanistic_evidence_db.jsonl` records + Novelty Matrix.
- **Output Contract:** Synthesis report, manuscript section, or grant Aim carrying explicit two-axis badges (`[Tier 1–3 / Hypothesis]` + `[Gene-total / Isoform-EM / Protein]`) and non-selective cross-cohort tables.

## 7. `independent-verifier` (Blinded Read-Only Forensic Reviewer — Veto Gate)
- **Subagent Type:** **`research`** *(Read-Only Sandbox, Zero Network Access — cannot alter files or fabricate live executions)* paired with pre-run outputs of `tools/verify_citations.py`, `tools/verify_prose_numbers.py`, and `tools/validate_registries.py`.
- **Skills Activated:** `independent-forensic-reviewer`
- **Input Contract:** Draft report/protocol, CSV tables directory, `research_os/` registries, and JSON audit receipts from the 3 deterministic CLI verifiers.
- **Output Contract:** `FORENSIC_REVIEW_RECEIPT` grading all 7 axes of Operating Instruction §7 (`CRITICAL` / `HIGH` / `MEDIUM` / `LOW`) and issuing `VERDICT: PASS` or `VERDICT: BLOCKED_REQUIRES_REVISION`.
