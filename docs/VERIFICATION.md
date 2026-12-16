# Verification record

Measured 16 Dec 2026 on Windows 11, Python 3.11.9, NumPy 2.4.6, pandas 2.3.3, scikit-learn 1.8.0, SciPy 1.17.1, Matplotlib 3.11.2, Streamlit 1.68.0, in a clean virtual environment built from `requirements-dashboard.txt`.

## Results

| Check | Result |
|---|---|
| `python -m unittest discover -s tests` | 31 tests passed, 0 failed, 0 skipped |
| Branch coverage of `strategy_ai` (`coverage run --branch`) | 99% (277 statements, 0 missed; 3 partial branches) |
| `python -m compileall -q strategy_ai tests dashboard.py` | passed |
| Spec CLI sequence (`demo` -> `forecast --quick` -> `study`) | passed |
| Dashboard runtime | headless Streamlit `AppTest`: empty state, all three tabs, metrics, tables, readiness gate blocks until all three boxes are checked |
| `ruff check` (E9, F, B, S) | clean |
| `bandit -r strategy_ai dashboard.py` | no findings |
| `pip-audit -r requirements-dashboard.txt` | no known vulnerabilities |

## Artificial fixture (software check only, not a finding)

9 facilities x 120 weeks, seed 42: 1,080 raw rows, 1,044 usable complete-lag rows, train/validation/test 621/207/216, 0 unseen test facilities. The validation-selected model was ridge; empirical band coverage on the fixture's holdout was 0.88 against a nominal 0.90 target. These numbers describe a random generator, not hospitals or the paper.

## Defects found and fixed during verification

- `python -m strategy_ai demo --sites N` crashed for N < 6 because the KPI fixture size was tied to the facility count. KPI rows now have their own `--kpi-sites` (default 9, identical default behaviour).
- `hashlib.file_digest` limited the code to Python 3.11+ without saying so. Replaced with a chunked SHA-256 helper (same digests); README now states 3.11+.
- The CLI had no tests; added `tests/test_cli_and_edges.py` (CLI, HHS suppression/coverage/occupied>capacity filters, malformed inputs, constant paired differences, Holm monotonicity, scenario and readiness validation, manifest hash round-trip) and `tests/test_dashboard.py`.

## Not done

- No official HHS facility CSV was obtained or run. The legacy HealthData.gov endpoints are retired (see `docs/DATASETS.md`); no mirror was used. External evaluation is pending.
- The original study could not be reproduced: its data, transcripts and code were not released.
- Rolling-origin validation, vintage-aware (as-of) evaluation and cluster-bootstrap skill tests are not implemented.
- GitHub Actions status is reported on the repository, not asserted here.
