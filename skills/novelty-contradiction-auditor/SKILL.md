---
name: novelty-contradiction-auditor
description: >-
  Evaluates scientific novelty, competing mechanistic explanations, and contradictory
  primary literature before elevating any working hypothesis or PhD Specific Aim.
  Use when assessing whether a proposed mechanism is genuinely novel, already published
  in a related tissue/disease, or contradicted by existing cohorts.
---

# Novelty & Contradiction Auditor

## Core Mandate (Operating Instruction §3 & §6)
Do **not** prioritize novelty over biological plausibility or statistical rigor. Every candidate hypothesis must survive a structured four-dimension audit:

1. **Prior-Art Matrix Across Granularity Levels:**
   - *Exact system & isoform:* Has the exact isoform/perturbation been tested in the target primary human cell type and disease state?
   - *Same gene, different lineage/species:* Was it tested only in mouse embryonic fibroblasts (MEFs), immortalized lines, cancer models, or serum biomarker cohorts?
   - *Established upstream mechanism:* Is an epigenetic/pharmacological effect (e.g., HDACi inducing a gene) already well known in oncology/neurology even if untested in epithelium? Attribute precedent explicitly.
2. **Contradiction & Heterogeneity Sweep:**
   - Search `DATASET_REGISTRY.yaml`, `mechanistic_evidence_db.jsonl`, and PubMed/EuropePMC specifically for **opposing or null findings** (never selectively report only the 1/4 significant cohort!).
   - Reconcile apparent paradoxes by checking: species/stimulus differences, differentiation stage, unseparated isoforms, or tissue-composition dilution.
3. **Retracted-Hypothesis Guard:**
   - Cross-check `HYPOTHESIS_REGISTRY.yaml` to ensure the proposal does not depend on any `retracted_do_not_revive` premise.
4. **Competing-Model Requirement:**
   - Formulate at least **two competing biological explanations** (including a non-causal or differentiation-confounded null model) and specify the decisive wet-lab experiment that separates them.
