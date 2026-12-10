---
name: independent-forensic-reviewer
description: >-
  Executes an adversarial, blinded 7-point quality-control review of any research
  report, statistical synthesis, manuscript section, or experimental protocol before
  acceptance. Designed to run inside a read-only `research` subagent paired with
  deterministic CLI verifiers (`verify_citations.py`, `verify_prose_numbers.py`,
  `validate_registries.py`).
---

# Independent Forensic Scientific Reviewer (Veto Gate)

## Architectural Role
To prevent confirmation bias, major scientific conclusions must be audited by a **separate, read-only `research` subagent** (`invoke_subagent` with `TypeName: "research"`, `Workspace: "inherit"`) combined with deterministic verification scripts. The reviewer has **veto authority**: no claim enters `MASTER_RESEARCH_CONTEXT.md` or a final report with an unresolved `CRITICAL` or `HIGH` finding.

## Mandatory 7-Point Verification Protocol (Operating Instruction §7)

1. **Automated Deterministic Pre-Checks (Run First):**
   ```bash
   python3 /home/antigravity/kiendono97/AG-agent/tools/verify_citations.py --input <target.md>
   python3 /home/antigravity/kiendono97/AG-agent/tools/verify_prose_numbers.py --report <target.md> --tables-dir <results/tables>
   python3 /home/antigravity/kiendono97/AG-agent/tools/validate_registries.py --research-os <research_os_dir>
   ```
2. **Blinded Read-Only `research` Subagent Audit Across 7 Axes:**
   - **Axis 1 — Citation Accuracy:** Every `PMID`/`PMCID`/`DOI` verified; preprint status (`v1`/`v2`) and species/model accurately disclosed.
   - **Axis 2 — Evidence-to-Claim Alignment:** Does every prose claim carry accurate two-axis badges (`[Tier 1–3 / Hypothesis]` + `[Gene-total / Isoform-EM / Protein]`)?
   - **Axis 3 — Methodological & Replication-Unit Validity:** Zero biopsy/section/cell pseudoreplication; explicit `n_unique_donors` reported; coordinate build (`hg19` vs `hg38`) and promoter strand/N-terminus verified.
   - **Axis 4 — Statistical Correctness:** Appropriate count/paired model; formal interaction contrast checked before any "synergy" wording; non-selective reporting of null/heterogeneous cohorts.
   - **Axis 5 — Numerical & Logical Consistency:** Zero mismatch between prose numbers, summary tables, figure labels, and `HYPOTHESIS_REGISTRY.yaml` (no resurrection of `retracted_do_not_revive` claims).
   - **Axis 6 — Alternative Explanations:** At least one competing biological or technical confounder evaluated per major claim.
   - **Axis 7 — Reproducibility Completeness:** Execution logs, runtime manifests, random seeds, and SHA256 hashes exist for every analysis described as completed.

## Verdict Format
Output a structured `FORENSIC_REVIEW_RECEIPT` classifying findings as `CRITICAL`, `HIGH`, `MEDIUM`, or `LOW`, ending with `VERDICT: PASS` or `VERDICT: BLOCKED_REQUIRES_REVISION`.
