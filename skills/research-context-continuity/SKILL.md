---
name: research-context-continuity
description: >-
  Recovers persistent project memory before any substantial research task and stages
  structured updates to MASTER_RESEARCH_CONTEXT.md, mechanistic_evidence_db.jsonl,
  DECISION_LOG.md, DATASET_REGISTRY.yaml, HYPOTHESIS_REGISTRY.yaml,
  ANALYSIS_REGISTRY.yaml, and OUTSTANDING_QUESTIONS.md after task completion.
  Use at the start and end of every multi-step biomedical research investigation.
---

# Research Context & Cross-Conversation Continuity

## When to Activate
Activate **before** planning or executing any substantial literature review, computational analysis, hypothesis evaluation, or experimental design, and **after** completing verified work to persist institutional memory across conversations.

## Phase 1: Mandatory Pre-Task Context Recovery
1. Locate the active private `research_os/` directory (typically `<private-research-repo>/research_os/`). Never store private project state inside a public skill/plugin repository.
2. Read in order:
   - `MASTER_RESEARCH_CONTEXT.md` — active biological scope, canonical isoform/genomic coordinates, and current PhD Aims.
   - `HYPOTHESIS_REGISTRY.yaml` — inspect both `active_*` hypotheses and **`retracted_do_not_revive`** entries so previously falsified claims are never proposed again.
   - `DECISION_LOG.md` — review methodological ADRs (e.g., donor-collapse rules, coordinate builds, statistical test choices).
   - `DATASET_REGISTRY.yaml` & `ANALYSIS_REGISTRY.yaml` — confirm whether the requested accession or statistical contrast has already been executed.
   - `mechanistic_evidence_db.jsonl` (or `MECHANISTIC_EVIDENCE_SUMMARY.md`) & `OUTSTANDING_QUESTIONS.md`.
3. State explicitly in your working plan:
   - Which existing verified findings/tables are reused;
   - Which retracted hypotheses are off-limits;
   - Which open bottleneck this task addresses.

## Phase 2: Post-Task Staged Continuity Protocol
Never silently mutate canonical registries with unverified claims. At task completion:
1. Run registry schema validation:
   ```bash
   python3 /home/antigravity/kiendono97/AG-agent/tools/validate_registries.py --research-os <path/to/research_os>
   ```
2. Generate a staged continuity proposal using `stage_continuity_update.py` into `research_os/staging/update_<YYYYMMDD_HHMMSS>_<slug>.md` with three strictly separated sections:
   - **A. Verified Findings** — backed by live-verified PMIDs/DOIs (`verify_citations.py`) or logged computational executions + SHA256 output hashes (`ANALYSIS_REGISTRY.yaml`).
   - **B. Preliminary Interpretations & Working Hypotheses** — tagged `[Tier 2]`, `[Tier 3]`, or `[Hypothesis — Wet-Lab Required]`.
   - **C. Pending Work & Updated Outstanding Questions**.
3. Present the staged delta to the researcher and promote changes into canonical `research_os/*` files only after Independent QC passes.
