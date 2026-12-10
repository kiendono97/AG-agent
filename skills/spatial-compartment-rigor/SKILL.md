---
name: spatial-compartment-rigor
description: >-
  Analyzes spatial transcriptomics (10x Visium, Xenium, CosMx, Slide-seq) with
  mandatory multi-section-to-donor collapse, anatomical compartment stratification,
  and zero-stromal-bleedthrough filtering. Use whenever analyzing spatial omics
  sections or testing compartment-specific differential expression.
---

# Spatial Transcriptomics Compartment & Anti-Pseudoreplication Rigor

*(Adapts spatial domain workflows from `GPTomics/bioSkills` [`MIT`], hardened against multi-section pseudoreplication and spot bleedthrough.)*

## Mandatory QC & Statistical Protocol
1. **Section-to-Donor Collapse (`donor_uid`):**
   - Spatial studies frequently profile `2–4` serial or replicate tissue sections (`R1`, `R2`) from a small number of individuals (e.g., `30` sections from only `14` donors and `3` healthy controls).
   - **Rule:** Section-level tables may be archived for QC transparency, but **primary hypothesis testing MUST collapse replicate sections to unique `donor_uid × condition` means/pseudobulks**. Use within-patient paired tests (`Wilcoxon signed-rank` / paired NB-GLM) for paired `Lesional vs Non-Lesional` biopsies, and report exact unique control donor counts (`n_HC`) honestly.
2. **Multi-Cell Spot Bleedthrough Control (55-µm Visium Spots):**
   - Because 55-µm Visium spots near basement membranes capture mixed epithelial + stromal mRNA, high-abundance stromal genes (`DCN`, `COL1A1`, or high-stromal genes like `GSN`) bleed into basal epithelial spots.
   - **Rule:** Alongside full anatomical compartment stratification (`Basal/DEJ`, `Differentiated Suprabasal`, `Inflamed Suprabasal`, `Dermis/Stroma`), always run a **strict zero-stromal-bleedthrough sensitivity filter** (e.g., `DCN == 0 & COL1A1 == 0` with canonical epithelial markers `> 0`) before claiming epithelial-intrinsic changes.
3. **Disease-Contrast Confounding in Pooled Spatial Correlations:**
   - When correlating genes across pooled `HC + NL + LS` donor-condition rows, explicitly report within-condition correlations alongside pooled correlations, noting when paired donors contribute multiple condition rows.
