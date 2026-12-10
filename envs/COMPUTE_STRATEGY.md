# 3-Tier Privacy- & Resource-Segregated Computing Strategy

This document operationalizes compute routing across **Antigravity Cloud VM (Tier 1)**, **GitHub Actions CI (Tier 2)**, and **External HPC / Institutional Clusters (Tier 3)**.

---

## Routing Decision Matrix

| Criterion | Tier 1: Antigravity Cloud VM | Tier 2: GitHub Actions (`bioinformatics-compute-engine`) | Tier 3: External HPC / Institutional SLURM |
| :--- | :--- | :--- | :--- |
| **Hardware Envelope** | `2 vCPU`, `7.8 GiB RAM` (`+8 GiB` swap), `~85 GB` SSD | Standard `ubuntu-24.04` (`2–4 vCPU`, `10 GiB` virtual address cap, `14m` timeout) | `32–128` CPU cores, `128–512 GiB` RAM, `A100`/`H100` GPUs |
| **Privacy & IP Clearance** | **Cleared for Private PhD Hypotheses** (attached private repo `<private-research-repo>`) | **PUBLIC NON-CONFIDENTIAL FIXTURES ONLY** (public logs & workflow inputs are world-readable!) | **Cleared for Private Raw Sequencing & Clinical Data** (under institutional IRB/DUA) |
| **Approved Workloads** | Bulk count DE (`DESeq2`, `PyDESeq2`, `edgeR QL`, `limma-voom`), `fgsea`, `GenomicRanges` peak-to-TSS, sparse CSR scRNA-seq (`<=150k` cells), Visium spot matrices, 300-DPI figures, citation/registry QC | Synthetic ground-truth smoke suite (`seed 20261207`), package lockfile verification, container build checks | Raw `FASTQ`/`SRA` alignment (`nf-core/rnaseq`, `nf-core/cutandrun`, `STAR`, `Salmon`, `RSEM`), `CellRanger`/`SpaceRanger`, `scvi-tools` GPU training, Nanopore/PacBio long-read isoform sequencing |
| **Cost Control** | Included in Antigravity workspace | `$0` standard public runner (`upload_results: false` default; never escalate to paid larger runners) | Requires explicit PI/researcher authorization before `sbatch` submission |

---

## Round-Trip Provenance Contract Between Tier 1 (Antigravity) and Tier 3 (HPC)

1. **Outbound Bundle (Generated on Antigravity VM):**
   - Antigravity writes deterministic pipeline parameters, `Dockerfile.compbio` (convertible via `apptainer build compbio.sif docker-daemon://...`), and [`hpc_slurm_nextflow_template.sh`](./hpc_slurm_nextflow_template.sh).
2. **Execution on External HPC:**
   - Raw `FASTQ`/`BAM` files remain on HPC scratch/project storage (`never` committed to Git).
   - The SLURM job emits processed count/junction/isoform tables (`<= 50 MiB`), `MultiQC` summary, container digest, and a `sha256sum` manifest.
3. **Inbound Re-Integration (Back into Private `<private-research-repo>`):**
   - Import only the processed tables + execution log + SHA256 manifest, register in `DATASET_REGISTRY.yaml` and `ANALYSIS_REGISTRY.yaml`, and validate via `tools/validate_registries.py`.
