---
name: literature-discovery-monitor
description: >-
  Discovers, deduplicates, and monitors primary biomedical literature and preprints
  across PubMed/PMC, Europe PMC, bioRxiv/medRxiv, OpenAlex, and ClinicalTrials.gov
  without hallucinating references. Use when surveying primary literature, checking
  recent preprints, or running recurring automated literature monitoring digests.
---

# Biomedical Literature Discovery & Automated Monitoring

## Core Principles
1. **Multi-Database Grounding:** Query complementary indices so neither peer-reviewed articles nor recent preprints are missed:
   - `pubmed_database` (`scripts/pubmed_api.py`) — authoritative PMID/PMCID, MeSH indexing, and PMC BioC open-access full text.
   - `literature_search_europepmc` — full-text snippet search, grant/dataset links (`GSE*`, `PRJNA*`, `E-MTAB-*`), and citation counts.
   - `literature_search_biorxiv` — latest preprints (`bioRxiv` / `medRxiv`) and version tracking (`v1`, `v2`, reviewed preprints).
   - `literature_search_openalex` — citation graph expansion (forward citing papers + backward references).
2. **Query Sanitization (Data Security §8):** Send **only** public gene symbols, pathway terms, disease MeSH terms, and accession numbers to external search APIs. Never embed unpublished experimental measurements or confidential manuscript text in query strings.

## Execution Procedure
1. Decompose the biological question into Boolean blocks (e.g., `(Gene/Isoform synonyms) AND (Cell type / Tissue) AND (Pathway / Disease)`).
2. Run batch queries via `tools/literature_monitor.py` or the vendored GDM database skills (`pubmed_database`, `literature_search_europepmc`, `literature_search_biorxiv`).
3. Deduplicate hits across sources by normalized `DOI` and `PMID`, explicitly recording:
   - `publication_status`: `peer_reviewed` | `reviewed_preprint` | `preprint_unreviewed` | `retracted`
   - `full_text_access`: `pmc_open_access_xml` | `publisher_oa_pdf` | `abstract_only_paywalled`
4. Pass all shortlisted references through `tools/verify_citations.py` before citing a single paper.

## Stopping & Honest-Labeling Conditions
- If only an abstract is accessible and specific quantitative parameters (concentration, `n`, statistical test, or supplementary figure) are behind a paywall, **stop** and mark those fields `UNVERIFIED_PAYWALLED_DETAIL` (or ask the researcher to upload the PDF to `/home/antigravity/upload/`). Never infer experimental details from an abstract summary.
