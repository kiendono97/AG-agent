#!/usr/bin/env bash
#SBATCH --job-name=biomed_rnaseq_isoform
#SBATCH --cpus-per-task=16
#SBATCH --mem=64G
#SBATCH --time=12:00:00
#SBATCH --output=logs/slurm_%j.log
#SBATCH --error=logs/slurm_%j.err
# Tier-3 HPC Reproducible Nextflow / Apptainer Handoff Template (Requires Explicit PI Approval Before Submission)

set -euo pipefail

export NXF_SINGULARITY_CACHEDIR="${SCRATCH:-/tmp}/nxf_singularity_cache"
export PYTHONHASHSEED=42

PIPELINE="${1:-nf-core/rnaseq}"
PIPELINE_REV="${2:-3.14.0}"
SAMPLESHEET="${3:?Usage: sbatch hpc_slurm_nextflow_template.sh <pipeline> <rev> <samplesheet.csv> <outdir> <genome_fasta> <gtf>}"
OUTDIR="${4:?Missing outdir}"
FASTA="${5:?Missing reference genome FASTA (verify GRCh38 vs GRCh37)}"
GTF="${6:?Missing GENCODE/RefSeq GTF}"

mkdir -p "${OUTDIR}/provenance" logs

echo "[Tier-3 HPC] Pipeline=${PIPELINE}@${PIPELINE_REV} | Samplesheet=${SAMPLESHEET} | Out=${OUTDIR}"
sha256sum "${SAMPLESHEET}" > "${OUTDIR}/provenance/input_samplesheet.sha256"

nextflow run "${PIPELINE}" \
  -r "${PIPELINE_REV}" \
  -profile singularity \
  --input "${SAMPLESHEET}" \
  --outdir "${OUTDIR}" \
  --fasta "${FASTA}" \
  --gtf "${GTF}" \
  --aligner star_rsem \
  --pseudo_aligner salmon \
  --seed 42 \
  -resume

find "${OUTDIR}" -maxdepth 3 -type f \( -name "*.tsv" -o -name "*.csv" -o -name "*results*" -o -name "multiqc_report.html" \) \
  -exec sha256sum {} + | sort -k2 > "${OUTDIR}/provenance/output_artifacts.sha256"

echo "[Tier-3 HPC] Completed. Import ${OUTDIR}/provenance/*.sha256 and processed matrices into private research_os/."
