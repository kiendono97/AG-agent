---
name: bio-compute-engine
description: >-
  Executes standardized, reproducible R/Bioconductor 3.21 (DESeq2, edgeR QL,
  limma-voom, limma microarray, fgsea multilevel, GenomicRanges peak-to-TSS) and
  Python matrix QC pipelines via the local bioinformatics-compute-engine checkout,
  producing SHA256 provenance manifests and sessionInfo() logs. Use for bulk RNA-seq,
  microarray, GSEA, and peak-to-TSS analyses.
---

# Bioinformatics Compute Engine Runner

## Overview
Wraps the validated [`kiendono97/bioinformatics-compute-engine`](file:///home/antigravity/kiendono97/bioinformatics-compute-engine/README.md) (`MIT`) locally inside the VM so private research analyses benefit from hardened R/Bioconductor 3.21 models without sending confidential hypotheses to public GitHub Actions.

## Input Contracts (Strict Enforcement)
- **Bulk Counts (`module: bulk`, methods `deseq2` | `edger` | `voom`):**
  - Raw non-negative integer counts only (`gene_id` first column, unique feature IDs). **Never** pass TPM, FPKM, CPM, or log-transformed values to raw-count models.
  - `samples.tsv`: `sample`, `condition`, optional `batch` (`~batch + condition`). At least 2 independent biological replicates per group; rank-deficient or batch-confounded designs must halt immediately.
- **Microarray / Pre-normalized Log2 (`module: microarray`):**
  - Appropriately normalized `log2` intensities (`limma` empirical Bayes moderated `t`-statistics). Never apply silent double-log transforms.
- **Pathway GSEA (`module: gsea`):**
  - Finite signed test statistics (`ranks.tsv`: Wald `stat`, signed `sqrt(F)`, or moderated `t`) + licensed `.gmt` gene sets (`10..500` overlapping genes, `fgsea` multilevel `seed=42`, `eps=1e-8`, `SerialParam`).
- **Genomic Peaks (`module: peaks`):**
  - 0-based half-open `BED` + 1-based strand-aware `tss.tsv` with explicit matching `genome` build (`GRCh38` or `GRCh37` — never mix builds or `1`/`chr1` naming).

## Local VM Execution Procedure
1. Activate the locked R/Bioconductor (`micromamba` `r-bioc321`) and Python (`uv`) environments.
2. Invoke `run.R` / `qc.py` / `manifest.py` against local staging directories, redirecting stdout/stderr to `<project>/logs/<analysis_id>.log`.
3. Capture `sessionInfo()`, `installed-packages.tsv`, `uv pip freeze`, and SHA256 manifests (`scripts/manifest.py`), then register the run in `ANALYSIS_REGISTRY.yaml`.

## Privacy Boundary
- **Local VM:** Approved for both private PhD hypotheses and public datasets.
- **Public GitHub Actions (`compute.yml`):** Restricted **exclusively** to synthetic fixtures and non-sensitive public smoke tests, and only with explicit user approval.
