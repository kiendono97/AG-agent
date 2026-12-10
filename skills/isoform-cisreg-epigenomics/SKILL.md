---
name: isoform-cisreg-epigenomics
description: >-
  Dissects alternative promoter/isoform regulation (DGE vs DTE vs DTU, signal-peptide
  verification, RSEM/Kallisto EM confidence intervals, DEXSeq/satuRn) and cis-regulatory
  chromatin occupancy (ChIP-seq, CUT&RUN, ATAC-seq, strict hg19 vs hg38 coordinate
  segregation, IDR/q<0.05 peak filtering). Use when mapping promoters, isoform switches,
  or TF/histone locus binding.
---

# Isoform Architecture & Cis-Regulatory Epigenomics

*(Adapts DGE/DTE/DTU formalisms from `GPTomics/bioSkills` [`MIT`] and protocol checks from `swaruplab/operon` [`MIT`], integrated with GDM `ensembl_database`, `encode_ccres_database`, `jaspar_database`, `unibind_database`, and `ncbi_sequence_fetch`.)*

## 1. Promoter & Isoform Identity Verification (Zero Promoter-Swap Tolerance)
Before labeling any genomic peak as "Isoform A promoter" vs. "Isoform B promoter":
1. Query authoritative RefSeq (`NM_*`) and Ensembl (`ENST*`) transcript coordinates via `ensembl_database` / `ncbi_sequence_fetch` on the **exact strand** (`+` vs `-`).
2. Inspect the translated N-terminal amino acid sequence (`1–40 aa`) to confirm functional localization signals (e.g., ER secretory signal peptide vs. cytosolic start) and exclude `nonsense_mediated_decay` (`NMD`) transcripts from protein-coding totals.
3. Maintain dual-build reference coordinates (`GRCh38/hg38` AND `GRCh37/hg19`) in `MASTER_RESEARCH_CONTEXT.md` and assert build homogeneity prior to peak intersection.

## 2. DGE vs. DTE vs. DTU & Short-Read EM Caveats
- **Gene-Level (`DGE`):** Standard GEO count matrices, 3'-tagged scRNA-seq, and standard Visium measure **total gene mRNA** (`[Gene-level total mRNA]`) and **cannot** distinguish overlapping isoforms.
- **Short-Read EM (`RSEM`, `Salmon`, `Kallisto`):** When isoforms share `>90%` downstream exons, short-read Expectation–Maximization estimates (`[Isoform-inferred, short-read EM]`) carry inferential uncertainty and library-prep sensitivity (`polyA+` vs. `RiboZero Total`).
  - **Mandatory Audit:** Report 95% posterior CIs (or inferential replicates via `fishpond/swish`), flag ultra-low-depth libraries (`< 30` expected gene reads), compare `polyA+` vs. `Total RNA` concordance, and treat short-read EM switches as **testable hypotheses requiring exon-junction RT-qPCR, long-read sequencing, or compartment Western blot validation**.

## 3. ChIP-seq / CUT&RUN / ATAC-seq Rigor
- Always report both total called peaks and **strict `q < 0.05` (or IDR-replicated) peak counts**, explicitly disclosing when public repositories provide single-replicate MACS2 narrowPeak files rather than IDR-intersected replicates.
- Distinguish peak `max_score` from integrated `sum_score` across broad enhancers.
