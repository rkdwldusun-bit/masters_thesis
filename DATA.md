# Data provenance and sample construction

These are processed aggregate public statistical series, preserved from the archived research panel and narrowed to the final thesis. Original source publications are cited below. The package does not claim to reproduce the earlier raw-file cleaning or to independently re-download every KOSIS/APFS observation.

## National crop panel

`data/national_crop_panel.csv` is a reduced extract of [verified_master_panel.csv at the archived October 1 revision](https://github.com/rkdwldusun-bit/masters_thesis/blob/374b9daaadf73678024a0135147cf69bf5f7633a/verified_results/verified_master_panel.csv), with final harvest-year timing from Table 3. Source: [Statistics Korea, Crop Production Survey (KOSIS)](https://kosis.kr). The original KOSIS table ID and production label are retained in each row.

- 1991–2024; six treated crops, 24 candidate comparison series (22 contribute to the main contrast).
- No fruit, potato, rice or price series in the national panel.
- `area_ha`: cultivated area in hectares; `yield_kg10a`: kg per 10 ares; `production_t`: metric tonnes. Log outcomes are calculated from positive observations.
- `pilot_year`: first pilot exposure; missing means no recorded pilot. A comparison crop must be observed and not yet exposed in every referenced year.
- `expansion_year`: first harvest covered by nationwide availability, as printed in Table 3. `product_table_year`: nationwide-sales calendar year (Table 5E). Onion and garlic autumn sales are shifted to the next harvest year in the main analysis.
- Candidate donors that do not contribute remain in the input because they are part of the stated candidate pool; eligibility is evaluated by the code rather than hard-coded.

## Municipal rice panel

`data/rice_municipality_panel.csv` is a reduced extract of [source_panel.csv in the archived rice repository](https://github.com/rkdwldusun-bit/rice_did/blob/5ebc403fe25021a77bba4a3db6c5c77f15d58b93/source_panel.csv). Source: KOSIS Crop Production Survey, table DT_1ET0033.

- Paddy-rice planted area (hectares) for 2000–2010.
- 2009- and 2011-entry cohorts only; excludes Nonsan (boundary consistency).
- 17 early and 9 later entrants; 286 municipality-years; `cohort` records entry year.
- The weir-adjacent sensitivity excludes Gumi (구미시), Sangju (상주시), Naju (나주시), Uiseong (의성군), retaining 22 municipalities and 242 observations.
- `source_row` preserves the source-panel row reference; `id`, `province`, and `name` preserve municipality identifiers and Korean names.

Rollout sources: Choi et al. (2010), *The performance and tasks of crop insurance*, KREI R615; MAFRA (2011a), as cited in the thesis.

## Insurance program summaries

`data/national_insurance_2001_2025.csv` uses the relevant fields from [archived verified APFS national summary](https://github.com/rkdwldusun-bit/masters_thesis/blob/374b9daaadf73678024a0135147cf69bf5f7633a/verified_results/verified_apfs_national.csv). 2024–2025 disaster-insurance loss ratios (97.9% and 119.9%), 2025 area and enrollment are from [MAFRA, February 1, 2026, p. 4](https://www.mafra.go.kr/bbs/home/792/594126/download.do). Payer components are monetary amounts in million KRW, with no financing data for 2025. Figure 3 reports unattributed residual shares for 2010–2011 only; it excludes the loading.

`data/selected_crop_insurance_2023.csv` retains the nine Table 1 crops from [archived APFS crop-level joined data](https://github.com/rkdwldusun-bit/masters_thesis/blob/00b60931ef577aca690d0d3aa2fc4a4c3bed5e64/audit/extracted/data/APFS_CROPJOIN23.csv). Area is in hectares; rates are percentages.

Original APFS public datasets:
- [Annual enrollment, 2024-12-31 version](https://www.data.go.kr/data/15068600/fileData.do)
- [Annual payments, 2023-12-31 version](https://www.data.go.kr/data/15068602/fileData.do)
- [Enrollment and payments by crop, 2023-12-31 version](https://www.data.go.kr/data/15126188/fileData.do)

## Inference

The national score method follows Appendix A: unexposed crop/year FE residuals, exposed residuals centered by the relevant equal-weight event contrast, cell-weighted crop scores, CR1-type score SE, and an exploratory symmetric interval from the 95th percentile of absolute Webb multiplier statistics. Area weighting retains the equal-weight residual centering. The rice bootstrap refits the restricted residual draws using municipality and year FE and CR1, and inverts the test over a 0.0002 grid. The original final random draws are not archived; the reconstructed fixed seed is documented rather than calibrated to printed p-values.
