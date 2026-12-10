---
name: wetlab-experimental-design
description: >-
  Designs rigorous wet-lab validation experiments for primary epithelial/immune cell
  culture, 3D organotypic tissue models, inducible differentiation-decoupled knockdowns,
  isoform-specific exon-junction RT-qPCR, intracellular vs secreted protein fractionation,
  randomization/blocking, and donor statistical power. Use when translating computational
  hypotheses into wet-lab protocols or PhD Specific Aims.
---

# Wet-Lab Experimental Design & Differentiation-Decoupled Controls

*(Adapts Fisher randomization, blocking, and replication principles from `K-Dense-AI/scientific-agent-skills/experimental-design` [`MIT`], tailored for molecular immunology and epithelial cell biology.)*

## Core Design Principles

1. **Biological Replication Unit (`n_donors`, Not Wells):**
   - In primary human cell culture (e.g., primary keratinocytes, fibroblasts, PBMCs) and 3D reconstructed organotypic epidermis (RHE), **independent biological donors (`n >= 4–6` paired donors)** are the unit of replication; duplicate/triplicate wells from the same donor on a plate are technical subsamples to be averaged within donor.
   - Always block treatments within donor (`randomized complete block design`) so every donor receives `Vehicle`, `Perturbation`, `Stimulus`, and `Rescue` arms on the same run.
2. **Decoupling Lineage Differentiation From Acute Mechanistic Function:**
   - Constitutive knockdown before differentiation (e.g., Day 0 siRNA prior to `Ca²⁺` switch) often collapses terminal differentiation (`FLG`, `IVL`, `KRT1/10`), making downstream inflammatory/stress shifts uninterpretable.
   - **Mandatory Control:** Design **acute post-differentiation depletion** (e.g., doxycycline-inducible shRNA or post-switch siRNA delivered *after* terminal differentiation plateau) AND verify invariant baseline differentiation markers (`KRT10`, `FLG`, `IVL`) across knockdown vs. control arms prior to inflammatory/ER-stress challenge.
3. **Isoform-Specific Assay Verification (Intracellular vs. Secreted Isoforms):**
   - *Transcript level:* Design forward primers inside **unique 5' isoform-specific exons** spanning the canonical splice junction into the first shared exon (verified via NCBI Primer-BLAST / `ncbi_sequence_fetch`), validated by melt-curve + amplicon size/sequencing and calibrated against plasmid/gBlock standards.
   - *Protein & compartment level:* Pair **whole-cell lysate** (`intracellular`) with **TCA-precipitated / concentrated conditioned supernatant** (`secreted`), including cytosolic lysis controls (`LDH` release / `GAPDH` absence in supernatant) and `Brefeldin A` ER-secretion blockade controls where relevant.
   - *Rescue specificity:* Compare re-expression of intracellular isoform vs. ER-signal-peptide isoform vs. exogenous recombinant protein addition.
4. **Power & Stopping Criteria:**
   - Pre-specify primary endpoint, paired effect size target (`Cohen's dz`), alpha (`0.05` w/ Holm/BH adjustment across primary readouts), and positive-control technical gate (e.g., `>= 70%` isoform mRNA/protein knockdown and robust `Stimulus vs Vehicle` induction before interpreting rescue arms).
