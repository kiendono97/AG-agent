---
name: citation-claim-verifier
description: >-
  Performs deterministic two-tier citation auditing: (1) live bibliographic verification
  of PMID, PMCID, and DOI against NCBI Entrez, Europe PMC, and CrossRef APIs (catching
  hallucinated citations, wrong years/journals, preprints, and retractions), and
  (2) semantic evidence-to-claim alignment checking. Use before finalizing any
  scientific report, literature review, or registry commit.
---

# Two-Tier Citation & Claim Alignment Verifier

## Tier 1: Deterministic Bibliographic Existence & Status Check
Run `verify_citations.py` against any Markdown file, JSONL evidence database, or explicit identifier list:
```bash
python3 /home/antigravity/kiendono97/AG-agent/tools/verify_citations.py --input <report.md_or_jsonl> --json-out <audit_citations.json>
```
Verify for every cited reference:
1. Identifier resolves HTTP 200 in NCBI PubMed/PMC, Europe PMC, or CrossRef.
2. First author surname, publication year, title keywords, and journal match the prose citation.
3. Publication status is accurately disclosed (e.g., `eLife Reviewed Preprint v2` or `bioRxiv preprint` is **never** cited as a finalized journal issue without version disclosure).
4. Retraction or expression-of-concern flags in PubMed/CrossRef (`RetractedPublication`, `update-to`) are zero.

## Tier 2: Claim-to-Source Alignment Checklist
For every in-text citation, verify against retrieved text/abstract/PMC XML:
- **Species & Cell-Type Match:** Did the cited paper actually test human primary cells, or mouse fibroblasts / cancer cell lines? If cross-species or cross-lineage, explicitly disclose the model in prose.
- **Direction & Statistical Threshold Match:** Does the cited paper support the claimed direction at `FDR < 0.05`, or was it a non-significant trend / subgroup observation?
- **Isoform vs. Gene-Total Fidelity:** Never cite a total-gene RNA-seq or serum ELISA paper as proving an intracellular isoform-specific mechanism.

## Hard Stopping Condition
If any citation fails Tier 1 resolution or exhibits a Tier 2 species/readout mismatch, **halt finalization**, remove or re-scope the claim, and log the correction.
