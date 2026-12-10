# Standardized Biomedical Research Workflows (`WF-01` – `WF-06`)

Every workflow specifies **Inputs**, **Procedure**, **Output Format**, **QC Criteria**, and **Hard Stopping Conditions**.

---

## `WF-01` — Primary Literature Discovery & 9-Field Mechanistic Curation
- **Inputs:** Research question, gene/pathway synonyms, target `research_os/` path.
- **Procedure:**
  1. Recover context (`research-context-continuity`) to skip already-curated `PMID`/`DOI` entries.
  2. Delegate discovery to `literature-scout` (`tools/literature_monitor.py` + `pubmed_database` / `literature_search_europepmc` / `literature_search_biorxiv`).
  3. Run `tools/verify_citations.py` on all candidate identifiers.
  4. Delegate extraction to `mechanistic-curator` to build 9-field JSONL records.
  5. Validate via `uv run tools/validate_registries.py --research-os <dir> --render-summary`.
- **Outputs:** Verified JSONL entries + updated `MECHANISTIC_EVIDENCE_SUMMARY.md` + citation audit JSON.
- **QC Criteria:** 100% live HTTP 200 identifier resolution; zero author/year/retraction errors; exact Figure/Table provenance.
- **Stopping Conditions:** Halt extraction of quantitative dose/`n` details if only an abstract is accessible — record `UNVERIFIED_UNAVAILABLE_DETAIL`.

## `WF-02` — Public Omics Dataset Onboarding & Donor-Deduplication Audit
- **Inputs:** Accession (`GSE*`, `ENCSR*`), assay type, biological contrast.
- **Procedure:**
  1. Check `DATASET_REGISTRY.yaml` to avoid duplicate onboarding.
  2. Download series matrix / metadata and compute SHA256 receipt (`data/manifests/<accession>.json`).
  3. Curate `samples.tsv` mapping `library_id` → `donor_uid`, `condition`, `visit_or_section`, `batch`, `genome_build`, and `measurement_level`.
- **Outputs:** Curated `samples.tsv`, SHA256 manifest, staged `DATASET_REGISTRY.yaml` entry.
- **QC Criteria:** `n_unique_biological_donors` explicitly separated from `n_raw_libraries_or_sections`; verified count scale (raw integer vs normalized vs log2).
- **Stopping Conditions:** Stop immediately if sample group or pairing metadata is missing/ambiguous — never guess sample identities.

## `WF-03` — Reproducible Transcriptomic, Single-Cell, Spatial & Cis-Regulatory Execution
- **Inputs:** Registered `dataset_id`, curated `samples.tsv`, pre-specified contrast & model, `random_seed = 42`.
- **Procedure:**
  1. Route to locked environment (`AG-agent/envs/.venv` for Python; `micromamba run -n r-bioc` for Bioconductor).
  2. Execute appropriate model:
     - Raw bulk counts → `DESeq2` / `edgeR QL` / `limma-voom` (`bioinformatics-compute-engine` + `PyDESeq2`).
     - scRNA-seq / Visium → `donor_uid`-collapsed pseudobulk paired Wilcoxon or donor-blocked NB-GLM + zero-stroma bleedthrough sensitivity filter.
     - `2 × 2` factorial → include explicit `A × B` interaction contrast.
  3. Redirect full stdout/stderr to `logs/<analysis_id>.log`; dump `sessionInfo()` and `uv pip freeze`; compute output SHA256 hashes.
- **Outputs:** Result `.csv`/`.tsv`, QC plots, execution log, runtime manifest, `ANALYSIS_REGISTRY.yaml` receipt.
- **QC Criteria:** Effect sizes + genome-wide `BH-FDR` reported; rank-full design matrix; exact `SHA256` match in `validate_registries.py`.
- **Stopping Conditions:** Stop on rank-deficient/confounded batch design, build mismatch (`hg19` vs `hg38`), or non-zero exit code.

## `WF-04` — Adversarial Novelty & Competing-Explanation Stress-Test
- **Inputs:** Candidate mechanistic claim + supporting `evidence_id`s and `analysis_id`s.
- **Procedure:**
  1. Check `HYPOTHESIS_REGISTRY.yaml` ensuring zero reliance on `retracted_do_not_revive` claims.
  2. `novelty-assessor` sweeps prior art across species, cell types, isoforms, and contradictory cohorts.
  3. Formulate `>= 2` competing biological/technical explanations and classify causal support (`necessity`, `sufficiency`, `direct_physical_occupancy`, `deconfounded_association`, `confounded_proxy`).
- **Outputs:** Hypothesis Dossier + staged `HYPOTHESIS_REGISTRY.yaml` entry.
- **QC Criteria:** All tested cohorts for target TF/pathway disclosed non-selectively.
- **Stopping Conditions:** Block promotion to `active_wet_lab_testing` if evidence rests solely on confounded bulk proxies without a cell/isoform-resolved rationale.

## `WF-05` — Differentiation-Decoupled Wet-Lab Validation Protocol Design
- **Inputs:** Active `H-AIM-*` hypothesis, RefSeq/Ensembl transcript sequences, expected effect size.
- **Procedure:**
  1. Fetch authoritative transcript sequences (`ncbi_sequence_fetch`) to map unique 5' isoform exons and splice junctions.
  2. Design donor-blocked (`n >= 4–6` primary human donors) perturbation timeline with post-differentiation inducible knockdown/rescue holding terminal differentiation baseline (`FLG`, `KRT10`, `IVL`) invariant.
  3. Specify paired intracellular lysate vs. conditioned-supernatant protein controls (`LDH`/`GAPDH` lysis check, `± Brefeldin A`) and power table.
- **Outputs:** Bench-ready Experimental Protocol + Primer/Assay Verification Table + Statistical Power Gate.
- **QC Criteria:** Distinguishes cytosolic vs. ER-signal secreted isoforms at both mRNA junction and protein compartment levels; includes positive/negative/differentiation controls.
- **Stopping Conditions:** Reject designs where pre-differentiation knockdown collapses lineage maturation without an acute post-differentiation control arm.

## `WF-06` — Blinded Independent Forensic Audit & Continuity Promotion
- **Inputs:** Draft report/protocol, `results/tables/`, `research_os/`, and numerical assertion JSON.
- **Procedure:**
  1. Execute `verify_citations.py`, `verify_prose_numbers.py`, and `validate_registries.py`.
  2. Invoke `independent-verifier` (`TypeName: "research"`, read-only, no network) to audit all 7 criteria of Operating Instruction §7.
  3. Resolve any `CRITICAL`/`HIGH`/`MEDIUM` findings until `VERDICT: PASS`.
  4. Stage registry deltas via `stage_continuity_update.py` for researcher approval.
- **Outputs:** `FORENSIC_REVIEW_RECEIPT.md` + staged continuity proposal in `research_os/staging/`.
- **QC Criteria:** `0` citation errors, `0` CSV-to-prose discrepancies, `0` retracted over-claims, `VERDICT: PASS`.
- **Stopping Conditions:** Hard block on any unresolved `CRITICAL` or `HIGH` audit finding.
