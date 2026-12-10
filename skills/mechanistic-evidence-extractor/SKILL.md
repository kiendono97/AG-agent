---
name: mechanistic-evidence-extractor
description: >-
  Extracts primary wet-lab and clinical experimental claims into structured 9-field
  records for mechanistic_evidence_db.jsonl, separating authors' claims from
  independent methodological critique, species/cell-type boundaries, and causality
  support (necessity, sufficiency, cis-occupancy, association). Use whenever reading
  or citing primary experimental papers.
---

# 9-Field Mechanistic Evidence Extraction

## Mandatory Extraction Contract (Operating Instruction §4)
Every experimental finding added to `mechanistic_evidence_db.jsonl` MUST populate all 9 structured groups and pass `tools/validate_registries.py`:

1. **`biological_system`**:
   - `species` (e.g., `Homo sapiens`, `Mus musculus`), `strain_or_cohort`, `tissue`, `cell_type` (distinguish primary cells vs. immortalized lines such as HaCaT vs. MEFs vs. 3D organotypic tissue), and `differentiation_or_activation_state`.
2. **`genotype_perturbation`**:
   - Exact genetic construct (`WT`, `siRNA`, `shRNA`, `CRISPR KO`, conditional `Cre` driver, isoform-specific overexpression/rescue) and whether perturbation occurred *before* or *after* lineage differentiation.
3. **`stimulus_conditions`**:
   - `agent` (e.g., `CaCl2`, `Poly(I:C)`, `TNF + IL-17A`, `Imiquimod`, `Tunicamycin`), `concentration`, and `duration` (`"NR"` / `"UNVERIFIED_UNAVAILABLE_DETAIL"` if not reported in accessible text).
4. **`groups_and_controls`**:
   - Biological replicate count (`n_biological` vs. technical replicates), donor pairing, vehicle/non-targeting controls, and differentiation-state controls.
5. **`methods_and_readouts`**:
   - Primary assay (`RT-qPCR`, `Western blot`, `bulk RNA-seq`, `scRNA-seq`, `Visium`, `ChIP-seq`, `CUT&RUN`, `ELISA`) and explicit `measurement_level`:
     - `gene_total_mrna` | `isoform_em_inferred` | `isoform_direct_junction_or_longread` | `protein_total` | `protein_compartment_fractionated` | `chromatin_occupancy`.
6. **`observed_results`**:
   - Quantitative effect direction, magnitude (`log2FC`, fold-change, `%`, `ρ`), statistical test, `p`-value, and multiple-testing adjusted `FDR` where applicable.
7. **`authors_interpretation`**:
   - Faithful summary of what the paper's authors concluded.
8. **`independent_assessment`**:
   - Critical evaluation of alternative explanations (e.g., differentiation collapse vs. direct transcriptional regulation; chemical off-target toxicity such as IMQ vs. TLR7/8-specific R848; cell-type cross-extrapolation from MEFs to human epithelial cells), `evidence_tier`, and `causality_support` (`necessity` | `sufficiency` | `direct_physical_occupancy` | `deconfounded_association` | `confounded_proxy` | `null_or_contradictory`).
9. **`source`**:
   - Live-verified `pmid`, `pmcid`, `doi`, `first_author_year`, `journal`, `publication_status`, and `exact_location` (exact Figure/Panel, Table, or Supplementary file).

## Validation Step
Always run:
```bash
python3 /home/antigravity/kiendono97/AG-agent/tools/validate_registries.py --research-os <path/to/research_os>
```
Zero schema violations or unverified `PMID`/`DOI` entries are permitted.
