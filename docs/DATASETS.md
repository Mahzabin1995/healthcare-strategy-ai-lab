# Data provenance and training dataset card

## Original research source — not available here
The original article (DOI 10.37547/tajas/Volume07Issue08-07) describes secondary quantitative sources (dashboards, reports, case studies, hospital admissions and operating-room logs) from selected digitally advanced institutions and interviews with 18 senior people across nine healthcare organizations, 45–60 minutes each. No named downloadable dataset, individual institution records, interview transcripts, raw sample sizes per metric, training set, model architecture parameters, train/test partitions, source hashes or code repository are disclosed. The paper states institutional identities were confidential. The original data are neither recreated nor reverse-engineered from summary claims. Obtain lawful access and authorization from the researchers before any actual reproduction.

## Independent extension A: public HHS historical capacity benchmark

- Title: COVID-19 Reported Patient Impact and Hospital Capacity by Facility.
- Official source: https://healthdata.gov/Hospital/COVID-19-Reported-Patient-Impact-and-Hospital-Capa/anag-cw7u
- Metadata/terms: same page; U.S. HHS Office of Chief Data Officer, public-domain U.S. government data as indicated on portal. Confirm dataset and download version, terms, and any updated details first.
- Status: historical dataset ceased required updates after May 3, 2024; last data update May 2, 2024. COVID-era weekly facility-level aggregate metrics, not contemporary live bed inventory.
- Why use it? It supports a concrete hospital-capacity forecasting demonstration related to the paper's planning and resource-allocation domains. It does not measure AI adoption, readiness, administrative savings, diagnostic error reduction or interview views.
- Source dictionary: https://healthdata.gov/stories/s/COVID-19-Reported-Patient-Impact-and-Hospital-Capa/nhgk-5gpv/
- Helpful field documentation mirror: https://cmu-delphi.github.io/delphi-epidata/api/covid_hosp_facility.html

**Location check (16 Dec 2026).** `https://www.healthdata.gov/api/views/anag-cw7u.json` returned `healthdata.endpoint.retired` ("This legacy HealthData.gov URL no longer serves data. Visit https://healthdata.hhs.gov/ ..."), and `healthdata.gov` itself did not accept connections from the verification machine. The links above are kept as the dataset's identifier (`anag-cw7u`) and may no longer resolve. A filtered Connecticut-only republication exists on data.gov (published by the State of Connecticut); it is a secondary copy and was **not** used. Obtain the current official CSV via https://healthdata.hhs.gov/ and record the exact URL before running the benchmark.

Once located, download the CSV using your authorized connection. Retain a local file as `data/hhs_capacity.csv` and record retrieval date, exact URI, metadata, version/last modified and SHA-256. The app's CSV adapter uses a narrow set of fields, so an official projection is also appropriate. Confirm actual headers before use. The data page and dictionary were found, but the actual CSV was not downloaded or executed here.

| Source field | Type | Model role |
|---|---|---|
| hospital_pk | text identifier | facility grouping, audit and display only; never a predictor |
| collection_week | date | target week / exact prior-week joining / calendar season |
| inpatient_beds_7_day_avg | nonnegative numeric | reported average staffed inpatient beds; lagged capacity only |
| inpatient_beds_used_7_day_avg | nonnegative numeric | reported average occupied inpatient beds; forecast target |
| inpatient_beds_7_day_coverage | count | optional, require seven reported days if available |
| inpatient_beds_used_7_day_coverage | count | optional, require seven reported days if available |

Never divide occupied inpatient beds by **total inpatient and outpatient beds** (different denominator). Do not replace -999999 or missing/suppressed values with zero. Invalid, negative, nonfinite, zero-capacity or occupied>capacity observations are excluded and audited; inspect these inconsistencies before analysis (different reporting coverage or definition changes can matter). Exact repeats are dropped; conflicting facility-week records require documented resolution. Facility identifiers are retained locally, not published in derived row exports without authorization. Exact weekly lags skip gaps/reporting-calendar changes rather than filling with future observations. Full-coverage filtering, complete four-week lags and recorded accuracy are selection criteria that may bias the usable sample; audit state, site type, date and reporting completeness separately.

### Training dataset — newly specified
Every row represents a target facility-week t. Outcome is the reported occupied inpatient bed weekly average at t. Inputs: occupied beds at t-1, t-2 and t-4 (t-3 also contributes to rolling statistics); four-prior-week mean and standard deviation; capacity and utilization at t-1; deterministic seasonal sine/cosine of target date. All four preceding occupied values must exist exactly 7 days apart. No patient identifiers or target-week capacity are model predictors.

Divide unique target weeks globally into the earliest 60% for training, next 20% for validation, final 20% for held-out test. Rows/percentages can differ from target-week percentages due to changing reporting pools. Record row counts and calendar ranges in manifest. Training fits all learned scaling/model parameters on training only. Validation selects the model by smallest pooled MAE and estimates a descriptive error radius; test period is never used for selection. Tests use one-week rolling-origin **hindcasts** with previous observed values; not a single multiweek future forecast. The historical export may contain revisions and previous-week values not known at a real decision timestamp. A true prospective deployment would require release-time vintages, reporting delays, and an external or future holdout. No causal AI effect or clinical metric can be inferred.

## Independent extension B: generated demonstration fixtures

Command creates a 9-facility × 120-week panel (1,080 raw rows at default), nine fictional matched before/after KPI rows, and 18 fictional respondent theme-marker rows. Values are random deterministic functions with documented seed, not copies of published aggregate improvements. The default fixture has a synthetic seasonal signal and proves software behavior only. Do not cite its p-values, scores or theme counts as empirical healthcare findings.

## Optional authorized mixed-methods aggregate inputs
A private, authorized CSV can contain one matched independent facility row with pseudonym, 0–4 maturity score and pre/post values for occupancy percentage, ED waiting time in minutes, elective cancellations percentage, and administrative cost index. Use consistent definitions and periods; provide denominators for rate analyses separately. Another CSV contains one anonymous respondent code and predefined analyst-assigned 0/1 markers for six themes. No transcript or quote input, identifiable or patient-level data, external service calls, or automatic qualitative coding. Consent and disclosure-control review are required. A real study needs documented codebook, independent review and interpretation, not just frequency tables.
