# Healthcare Strategy AI Research Lab

**A reproducible companion to the published strategic healthcare AI and business IT study, with a research spotlight on Mahzabin Binte Rahman, Trine University.**

This research software converts organizational AI and business intelligence concepts into a testable workflow. It helps researchers investigate how historical facility-level data may inform capacity forecasts, compare operational before/after outcomes, organize qualitative coding evidence, and document human oversight and technology readiness. It prioritizes transparency, evidence quality, and careful interpretation rather than claiming software can replace healthcare management judgment.

## Research spotlight: Mahzabin Binte Rahman

Mahzabin Binte Rahman is a coauthor of the 2025 paper *Leveraging artificial intelligence for strategic decision-making in healthcare organizations: a business it perspective*. The article identifies her Master of Science in Business Analytics affiliation at Trine University, USA. Her coauthored research highlights an important interdisciplinary area: the relationship between healthcare strategy, AI-enabled analytics, and business information systems. This companion is an opportunity for researchers and authorized contributors to advance that work through an auditable implementation, reproducible experiments and clear methods documentation.

- [Google Scholar profile (supplied)](https://scholar.google.com/citations?user=2YdyhAoAAAAJ)
- [GitHub profile (supplied)](https://github.com/Mahzabin1995)
- [Published article DOI](https://doi.org/10.37547/tajas/Volume07Issue08-07)
- [Publisher PDF](https://theamericanjournals.com/index.php/tajas/article/download/6550/6039/8645)

The published authors, in order, are Keya Karabi Roy, Maham Saeed, Mahzabin Binte Rahman, Kami Yangzen Lama and Mustafa Abdullah Azzawi. The paper does not contain a task-level author-contribution statement. Specific methodology, design, coding, writing or validation roles should be stated only after verification. See [contribution documentation](docs/CONTRIBUTIONS.md). New code is an independently prepared companion implementation; acknowledge real contributions, including AI assistance.

## Research goals and architecture

The source paper investigated institutional AI adoption using secondary quantitative evidence and qualitative interviews, rather than disclosing a particular trained predictive model. This repository separates three complementary tracks:

```mermaid
flowchart TD
    A[Public historical HHS data or explicit artificial fixture] --> B[Facility-week validation and audit]
    B --> C[Exact prior-week features]
    C --> D[Chronological train / validation / test]
    D --> E[Persistence / Ridge / Random Forest / HistGB]
    E --> F[Validation MAE model selection]
    F --> G[Later-period forecast and descriptive uncertainty]
    H[Authorized paired aggregates or artificial fixture] --> I[Paired tests / effects / exploratory maturity associations]
    J[Anonymous manual theme markers or artificial fixture] --> K[Theme summary with denominators]
    G --> L[Local research dashboard]
    I --> L
    K --> L
    L --> M[Hypothetical sensitivity calculations]
    N[Privacy / independent validation / oversight gates] --> O[Human review]
    M --> O
```

- **Predictive analytics:** one-week-ahead occupied inpatient bed forecasts using facility-level weekly historical values; no patient data. Compare models to persistence on common holdout rows. This extends the paper's predictive analytics and resource-planning concepts, not a replication.
- **Matched institutional evaluation:** paired differences, t-test, confidence intervals, Cohen's dz, Holm correction, exploratory maturity regression and ANOVA when groups permit. This instantiates described statistical procedures using independently generated or supplied authorized aggregates.
- **Qualitative evidence:** analyst-assigned theme markers and respondent denominators. No transcript generation, no real stakeholder quotes, no automatic inference from counts.
- **Decision-review support:** transparent hypothetical capacity/cost inputs, explicit governance gates, and descriptive readiness score. No operational, clinical or investment decision recommendation.

## Publication results (reference only)

| Reported metric | Original article |
|---|---:|
| Bed occupancy | 81.3% to 91.7% |
| Emergency department waiting time | ~22% reduction |
| Elective surgery cancellations | 12.1% to 6.7% |
| Administrative costs | 18.5% reduction in section 8 |
| Claim denials | 26.2% reduction |
| Procurement costs | 14.6% reduction at two hospitals |
| Executive investment approvals | 28 days shorter on average |
| High-risk identification accuracy (one site) | 72% to 87% |

Source pp. 85–86; abstract separately refers to 45% fewer diagnostic errors and 30% lower management expense. Those are not automatically equivalent to results-section metrics. The source does not provide enough raw data to reproduce statistics or attribute changes causally. See [complete publication analysis](docs/PAPER_ANALYSIS.md) for qualifications.

## Data source

The original secondary datasets and interview records were not released in the article. Our independent, historical data option is the official [HHS hospital capacity dataset](https://healthdata.gov/Hospital/COVID-19-Reported-Patient-Impact-and-Hospital-Capa/anag-cw7u), which ceased updates in May 2024. The [dataset card](docs/DATASETS.md) describes source fields, acquisition, quality checks, split rationale and private-data restrictions. The HHS dataset is not the article's original data and does not measure organizational AI effects.

## Run the companion

Python 3.11 or newer (tested on 3.11; CI runs 3.11 and 3.12). Use a clean virtual environment.

```bash
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements-dashboard.txt
python -m unittest discover -s tests -v
```

### 1. Artificial fixtures: complete offline example

```bash
python -m strategy_ai demo --out data/fixture --sites 9 --weeks 120 --seed 42
python -m strategy_ai forecast --csv data/fixture/facility_weeks.csv --kind synthetic_demo --out runs/forecast --quick
python -m strategy_ai study --kpis data/fixture/kpis.csv --themes data/fixture/theme_markers.csv --kind synthetic_demo --out runs/mixed
```

This generates 1,080 synthetic facility-week rows, nine artificial paired site rows and 18 artificial theme-marker rows. The results demonstrate functionality only. The fixtures are not fit to the paper's reported effects.

### 2. Independent public dataset experiment

Obtain the official CSV from HHS, inspect its headers and terms, and save it privately as `data/hhs_capacity.csv`. **Check the location first:** when last checked (16 Dec 2026) the legacy `healthdata.gov` dataset and API endpoints returned a retirement notice pointing to the [HHS migration page](https://healthdata.hhs.gov/). Confirm the current official download there before use; see [dataset card](docs/DATASETS.md).

```bash
python -m strategy_ai forecast --csv data/hhs_capacity.csv --kind hhs_historical --out runs/hhs_historical --seed 42
```

A fresh output path is mandatory. Start with a documented, pre-specified subset of facilities/time range to limit compute and validate schema, preferably selected before observing outcomes. The package has not run on any external HHS file; row counts, runtime and results are pending until an official CSV is obtained. The adapter rejects conflicting records; investigate duplicates and revisions before proceeding. Holdout rows are later by target week, not randomized, with models fitted on the early period only. This is a historical one-week hindcast conditional on prior values already being available, not a prospective deployment or long-horizon simulation.

### 3. Local dashboard

```bash
python -m pip install -r requirements-dashboard.txt
streamlit run dashboard.py --server.address 127.0.0.1
```

Select a completed forecast or mixed-methods run. View held-out metrics, a facility's observed/forecast historical timeline, predictive residual bands, and validation-only feature importance. Review paired differences and coded themes. Change illustrative scenario assumptions to observe arithmetic; do not use values for staffing, care allocation or financial decisions. The rubric checks documented privacy, validation and oversight conditions, but even all checked does not authorize deployment.

## Output inventory

| Artifact | Contents |
|---|---|
| report.json | data provenance, split counts/ranges, training/validation policy, metrics, warnings |
| manifest.json | source SHA-256, versions, seeds, output hashes |
| metrics.csv | all-model validation and holdout MAE, RMSE, WAPE, R² |
| test_predictions.csv | private historical predictions, observed values, interval, last reported capacity |
| site_metrics.csv | private facility metrics and coverage |
| validation_importance.csv | validation-only marginal permutation diagnostics (or explicit persistence note) |
| forecast.png / residuals.png | computed historical forecast and residual charts |
| paired_kpis.csv | paired differences, CIs, effects and corrected p-values |
| association.json | exploratory maturity association and ANOVA if estimable |
| theme_summary.csv | manually assigned theme prevalence with denominators |
| study_manifest.json | explicit fixture/authorized provenance and source fingerprints |

## Model and statistical safeguards

Features use exact four prior weeks and target-date seasonality only. No target-week capacity, facility identity, or future values in predictors. Compare the same holdout rows for all models. Validation selects the model and computes 90th-percentile absolute-error radius; interval is empirical, not a conformal guarantee. Do not interpret occupancy forecasts as unmet demand, actual staff requirements, or clinical advice. Correlated features complicate importance interpretation. Real publication delay and revision behavior need a vintage-aware evaluation.

Matched KPIs assume comparable periods and independent site pairs. A paired change uses post minus pre; administrative-cost association uses pre minus post. Tests are exploratory and not causal. A high or rising occupancy rate is not automatically a favorable outcome. No actual AI intervention assignment, medical diagnosis, causal model, or original interview reproduction is supplied. For genuine confidential research, review ethics, institutional rules, de-identification and authorization before any data processing.

## Verification

See [verification record](docs/VERIFICATION.md) for exact test status. Tests use generated fixtures only (31 tests, including a headless Streamlit run of the dashboard; measured branch coverage of `strategy_ai` is 99%, CI fails below 80%). External HHS evaluation is pending. Remote CI status is shown on the repository's Actions tab.

## Citation and responsible release

Roy, K. K., Saeed, M., Rahman, M. B., Lama, K. Y., & Azzawi, M. A. (2025). Leveraging artificial intelligence for strategic decision-making in healthcare organizations: a business it perspective. *The American Journal of Applied Sciences*, 7(8), 74–93. https://doi.org/10.37547/tajas/Volume07Issue08-07

The publication identifies a Creative Commons BY 4.0 license. Dataset terms are independent. This new code is separately authored software and its release license/permissions require owner approval. No credentials, raw source tables, respondent narratives, generated data or private outputs should be committed. Only publish approved aggregate research artifacts with clear provenance. No production or clinical validation is claimed.
