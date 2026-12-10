---
name: biostatistics-qc-audit
description: >-
  Enforces statistical validity across biomedical analyses: formal factorial interaction
  testing before any "synergy" claim, paired vs unpaired longitudinal tests, bulk
  tissue-deconvolution sensitivity audits, non-selective cross-cohort reporting,
  genome-wide BH-FDR + effect sizes, and programmatic CSV-to-prose verification.
  Use during statistical modeling and pre-publication QC.
---

# Biostatistics & Methodological QC Audit

*(Adapts statistical modeling checks from `K-Dense-AI/scientific-agent-skills` [`MIT`] and `kiendono97/bioinformatics-compute-engine` [`MIT`].)*

## 7 Mandatory Biostatistical Audit Checks

1. **No "Synergy" Without a Significant Interaction Term:**
   - In `2 × 2` factorial experiments (`Vehicle`, `Stimulus A`, `Stimulus B`, `A + B`), never describe `A + B` as "synergistic" unless the formal donor-paired interaction contrast `(AB - A - B + Veh)` passes statistical significance (`FDR < 0.05`). If `AB` is significant vs. `Veh` while the interaction is non-significant, report strictly as **"combined/additive effect"**.
2. **Paired Longitudinal & Within-Subject Matching:**
   - Sort and align subject/donor IDs explicitly before calling `scipy.stats.ttest_rel`, `wilcoxon`, or `~ donor + condition` GLMs. Only fall back to unpaired tests (`MWU` / Welch) when public metadata genuinely lacks subject-linking IDs (and disclose that limitation inline).
3. **Bulk Deconvolution & Tissue-Overshoot Sensitivity:**
   - Linear residuals on 2–4 stromal marker genes (e.g., `Gene ~ 1 + DCN + COL1A1`) are coarse tissue-composition proxies (`[Confounded/Bulk Proxy]`). Always report `R²`, check whether the reference stromal markers overshoot baseline during healing/remodeling, and never claim cell-intrinsic or isoform-specific persistence from bulk residuals alone.
4. **Anti-Selective-Reporting Rule:**
   - When multiple public cohorts exist for a TF perturbation or stimulus, report **all** tested cohorts in the summary table with exact genome-wide `BH-FDR` (e.g., `"4/4 directionally negative, 1/4 FDR < 0.05, 2/4 nominal p < 0.05, 1/4 ns"`).
5. **Un-replicated Screens (`n = 1` per perturbation):**
   - Always plot and tabulate negative-control distribution bounds (`NEG_min` to `NEG_max`). Candidates near the negative-control ceiling are strictly `[Tier 3: Exploratory]`.
6. **Effect Sizes + Exact Multiple-Testing Scope:**
   - Always report effect size (`log2FC`, mean difference, Spearman `ρ`) alongside `p`-value and `BH-FDR`, explicitly stating the denominator `M` of tested hypotheses (genome-wide vs. targeted panel).
7. **Zero CSV-to-Prose Transcription Drift:**
   - Run `tools/verify_prose_numbers.py` to confirm every mean, `log2FC`, `p`-value, and `FDR` written in Markdown matches the underlying machine-readable CSV/TSV output within rounding tolerance.
