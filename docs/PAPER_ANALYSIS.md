# Publication-to-implementation analysis

Roy, K. K., Saeed, M., Rahman, M. B., Lama, K. Y., & Azzawi, M. A. (2025). Leveraging artificial intelligence for strategic decision-making in healthcare organizations: a business it perspective. *The American Journal of Applied Sciences*, 7(8), 74–93. Published August 18, 2025. DOI https://doi.org/10.37547/tajas/Volume07Issue08-07. Publisher PDF https://theamericanjournals.com/index.php/tajas/article/download/6550/6039/8645. The supplied article indicates CC BY 4.0.

## Study contribution
The study connects strategic decision-making with business IT infrastructure, data governance, financial/operational analysis, leadership and workforce readiness. A useful insight is that prediction is only one component: institutional processes and oversight are needed to translate evidence into strategic action. The paper's original contribution is an organizational, mixed-methods investigation and framework, not a defined trained ANN or new ML algorithm. The new companion operationalizes selected concepts as a facility-week forecasting benchmark, a paired-analysis and manually-coded theme scaffold, a local dashboard and an illustrative governance module.

## Original research design
Section 3 (pp. 77–79) reports a mixed-methods design: secondary quantitative sources and qualitative interviews with 18 senior leaders from nine digitally advanced public/private organizations in North America, Western Europe and parts of Asia-Pacific; interviews 45–60 min. Quantitative methods described: descriptive measures, paired t-tests, ANOVA and regression relating business IT maturity to change, using SPSS 28 and Python NumPy/Pandas/scikit-learn. Qualitative method: six-step Braun and Clarke thematic process (familiarization, initial coding, theme development/review, naming, final report). The article discusses informed consent, anonymity, triangulation and participant checking. It does not publish site-level records, source identifiers for each dataset, original code, exact p-values/effect sizes, actual interview quotes, model setups, train/test data, or a defined model training pipeline. No independent reproduction is claimed.

## Paper-reported numbers: evidence ledger, not reproduced
| Page/section | Metric | Reported result / calculated change |
|---|---|---|
| p. 74 abstract | Diagnostic errors | 45% reduction (also discussed as a case-study claim in literature review); do not conflate with diagnostic accuracy |
| p. 74 abstract | Management expense | 30% reduction; Section 8 reports a different 18.5% admin-cost reduction, possibly distinct scopes not reconciled |
| p. 85 results | Bed occupancy | 81.3% → 91.7%, +10.4 percentage points; higher occupancy is not always desirable |
| p. 85 | ED wait | about 22% lower |
| p. 85 | Elective surgery cancellations | 12.1% → 6.7%, −5.4 percentage points (about −44.6% relative) |
| p. 85 | Administrative costs | 18.5% lower |
| p. 85 | Claim denials | 26.2% lower |
| p. 85 | Procurement cost | estimated 14.6% lower in two private hospitals over 18 months |
| p. 85 | High-risk identification accuracy, one hospital | 72% → 87%; +15 points, task/ground truth not specified sufficiently |
| p. 85 | Major investment approval | average 28 days shorter |
| p. 85 | Executive dashboards | 5 of 9 organizations |
| p. 85 | IT responsiveness | up to 34% faster |
| p. 85 | Integrated data sources | at least 15 linked sources in hospitals described as more frequent users |
| p. 85 | Cloud-native system performance | 99.98% system operation and 65% reduction in manual data processing |
| p. 85 | Executive reports | >80% saw benefits; 72% cited resistance and 61% initially found integration challenging (percentages as reported; do not infer exact counts) |
| p. 86 | AI implementation cost & payback | reported $850,000–$2.7M per organization and average 22 months to payback; not validated ROI or financial advice |

These are reported claims, not proof of causality. The paper does not disclose sufficient denominators, paired values, variance, model training metrics or statistical output to independently recompute confidence intervals or tests. The study favors digitally mature organizations, has a small sample and short time horizon, and reports heterogeneous applications. There may be selection bias, confounding, time trends, response bias and varying metric definitions. Before/after alone does not isolate AI effects.

## Figure mapping
- Fig. 1 p. 77: hierarchy of adoption factors; new readiness rubric with transparent equal weights and explicit privacy/validation/human review gates. No validated score.
- Fig. 2 p. 79: layered mixed-methods workflow; companion two separate analysis tracks and a documented joint interpretation.
- Fig. 3 p. 81: strategic application domains; forecast dashboard operationalizes capacity planning only, paired KPI scaffold supports independent evaluation; no invented radial scores.
- Fig. 4 p. 84: conceptual IT/organizational readiness and impact; scenario/governance rubric illustrates decision review, not fitted 3D response surface or causal dose-response function.
- Fig. 5 p. 86: performance categories; new independent paired analysis outputs effect-size tables and denominators, not a reproduction of unreleased organization metrics.

## Improving reproducibility responsibly
Collect matched institution observations and definitions, log data sources, dates and exposure status, pre-register outcomes, use paired differences with 95% t intervals and Holm correction, examine assumptions and small N, account for site clustering and baseline differences, add comparison groups and interrupted time series or difference-in-differences only if assumptions are supported. For real qualitative work use consent, manual coding, codebook review and triangulation; no fabricated respondent statements. Theme frequencies are descriptive and not a substitute for interpretation. In the extension's predictive track compare persistence, Ridge, RF and histogram gradient boosting on time-ordered validation and later test. Evaluate MAE, RMSE, WAPE, R², facility-level metrics and descriptive residual interval coverage; report honest null/negative results.

## Implementation references
- HHS facility capacity: https://healthdata.gov/Hospital/COVID-19-Reported-Patient-Impact-and-Hospital-Capa/anag-cw7u
- scikit-learn time-series example: https://scikit-learn.org/stable/auto_examples/applications/plot_time_series_lagged_features.html
- SciPy paired t-test: https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ttest_rel.html
- Source text: DOI above. No unauthenticated quotes are attributed to the interviews.
