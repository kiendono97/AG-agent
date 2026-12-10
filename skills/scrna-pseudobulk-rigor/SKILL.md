---
name: scrna-pseudobulk-rigor
description: >-
  Analyzes single-cell RNA-seq datasets (Scanpy, AnnData, sparse CSR/TruncatedSVD/Leiden,
  scvi-tools) with mandatory repeat-biopsy/visit donor deduplication (donor_uid),
  cell-type fractional transcript accounting, and donor-level paired pseudobulk
  hypothesis testing. Use for all scRNA-seq differential expression, cell-state,
  and co-expression analyses.
---

# Single-Cell RNA-seq & Donor-Deduplicated Pseudobulk Rigor

*(Adapts raw-count AnnData contracts from `K-Dense-AI/scientific-agent-skills` [`MIT`] and protocol checkpoints from `swaruplab/operon` [`MIT`], hardened with forensic anti-pseudoreplication rules.)*

## Non-Negotiable Statistical Rules
1. **Cells Are Not Independent Biological Replicates:**
   - Never report cell-level Wilcoxon/t-test `p`-values (`n = 20,000 cells`) as proof of patient-level differential expression. All group comparisons (`Lesional vs Non-Lesional`, `Disease vs Healthy`) MUST aggregate counts/CPM to **biological donor pseudobulk (`donor_uid × condition × cell_type`)**.
2. **Repeat-Visit & Duplicate-Biopsy Deduplication:**
   - Audit sample metadata for longitudinal repeat visits (e.g., `V1`/`V3`) or multiple biopsies from the same individual (`A`/`B`). Normalize to a canonical `donor_uid` and collapse technical/repeat biopsies within `donor_uid × condition` before running paired Wilcoxon or NB-GLM (`DESeq2`/`PyDESeq2`) tests.
3. **Minimum Cell & Donor Thresholds:**
   - Require `>= 10–15` QC-passed cells per `donor_uid × substate` before computing donor pseudobulk expression or correlations; disclose exact `n_unique_donors` per arm (noting minimum achievable exact Mann–Whitney `p`-values for small cohorts, e.g., `n = 3 vs 3` cannot yield two-sided `MWU p < 0.10`).
4. **Memory-Bounded Execution on 8-GiB Cloud VMs:**
   - Keep matrices in `scipy.sparse.csr_matrix` (`float32`/`int32`), use sparse dispersion HVG selection + `TruncatedSVD(random_state=42)` + C-`igraph` Leiden clustering (`seed=42`), and garbage-collect intermediate dense arrays.
5. **Lineage Supply vs. Intrinsic Per-Cell Rate:**
   - Always compute both (a) `% of total tissue transcripts supplied by each lineage` and (b) `within-lineage per-donor CPM/log2FC` so cellular infiltration/depletion (e.g., loss of late-differentiated granular keratinocytes) is cleanly separated from per-cell transcriptional repression.
