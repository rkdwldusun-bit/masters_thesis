# Government Intervention in South Korea's Crop Disaster Insurance

**Replication materials for Jiyeon Kang's 2026 Master of Public Policy thesis, KDI School of Public Policy and Management.**

This repository is a cleaned, runnable reconstruction of the empirical analyses in the final thesis, *Government Intervention in South Korea's Crop Disaster Insurance: An Empirical Analysis of Cultivated Area, Yield, and Production*. It replaces the September development specifications (seven crops, earlier timing conventions, fruit and price analyses) with the final six-crop and municipal rice comparisons.

## Reproduce the analysis

Tested with Python 3.12.16. From the repository root:

```bash
python -m venv .venv
# Activate .venv, then:
python -m pip install -r requirements.txt
python run_all.py
```

The driver regenerates the tables and figure data in `results/`, renders data-based figures as PDF in `results/figures/`, and checks estimates against the thesis. No data downloads or API keys are needed; the included panels are frozen analysis inputs, not the entire original raw-data archive.

## Repository structure

| Path | Contents |
|---|---|
| [data/](data/) | National crop and municipal rice analysis panels; APFS program summaries |
| [analysis/descriptive.py](analysis/descriptive.py) | Table 1, Table 3, Figures 2–3 |
| [analysis/national.py](analysis/national.py) | National comparisons, alternative specifications, exploratory inference, crop influence and pre-trends |
| [analysis/rice.py](analysis/rice.py) | Municipal fixed effects, CR1, Webb wild cluster bootstrap-t, and diagnostic checks |
| [analysis/figures.py](analysis/figures.py) | Data-based figure rendering |
| [analysis/validate.py](analysis/validate.py) | Comparison with printed thesis estimates |
| [results/](results/) | Machine-readable tables, figure series, and validation |
| [DATA.md](DATA.md) | Data provenance, variables, timing and sample restrictions |

## Results and reproducibility

| Thesis item | Reconstructed output |
|---|---|
| Table 1 | [Crop enrollment and loss ratios](results/table_1.csv) |
| Table 2 | [National sample summary statistics](results/table_2.csv) |
| Table 3 | [Pilot and expansion timing](results/table_3.csv) |
| Tables 4–6 | [National contrasts and sensitivity](results/tables_4_5_6.csv); [area weights](results/table_6_weights.csv) |
| Tables 7–8 | [Rice pre-pilot characteristics](results/table_7.csv); [fixed-effects estimates](results/table_8.csv) |
| Table 9 | [Pre-pilot growth](results/table_9.csv) |
| Appendix Table A1 | [Leave-one-crop-out contrasts](results/table_A1.csv) |
| Figures 2–3 | [Enrollment and loss ratios](results/figure_2.csv); [pure-premium shares](results/figure_3.csv) |
| Figures 6–8 | [National event time](results/figure_6.csv); [crop-specific means](results/figure_7.csv); [rice event study](results/figure_8.csv) |

The conceptual illustrations (Figures 1, 4 and 5) are not empirical analyses and are not regenerated. The thesis PDF is not redistributed here.

All 64 point-estimate and standard-error checks for Tables 4–6 and 8 agree with the printed values to their reported three decimal places. Table 2 sample counts, Table 9 standardized differences and Appendix Table A1 contrasts also pass automated checks. The aggregate production contrast is -0.002 log points; the rice coefficient is -0.021 log points (26 municipalities, 286 municipality-years).

**Important limitation:** the archive did not contain the exact final execution scripts or random-number seed. The code here reconstructs the final specifications in Python from the documented methods and frozen inputs; it is not represented as the original code executed for the submitted manuscript. The national score multiplier is exploratory (neither null-imposed nor studentized); rice uses null-imposed, CR1-studentized wild cluster bootstrap-t with test inversion. Both use 9,999 Webb draws with a new fixed seed, 20261221. Bootstrap intervals and p-values do not match every printed value exactly; see [thesis_comparison.csv](results/thesis_comparison.csv). In particular, Figure 6's production pre-pilot joint p-value is 0.0485 in the reconstruction versus 0.0535 in the thesis. This crosses the conventional 0.05 threshold, reinforcing why the national inference is described as exploratory. The maximum interval-endpoint discrepancy across the audited national and rice tables is approximately 0.009 log points. No reported thesis result was overwritten or used as an input to an estimator.

The national comparisons are descriptive contrasts; divergent pre-pilot trajectories, changing crop coverage and few treated clusters limit causal interpretation. The municipal rice comparison is limited to the first two post-pilot years.

## Citation

Kang, J. (2026). *Government Intervention in South Korea's Crop Disaster Insurance: An Empirical Analysis of Cultivated Area, Yield, and Production* [Master's thesis, KDI School of Public Policy and Management].
