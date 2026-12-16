import json
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd

from strategy_ai import __main__ as cli
from strategy_ai.analysis import (demo_kpis, demo_themes, holm, paired_analysis,
                                  run_study, theme_summary)
from strategy_ai.data import demo_panel, file_hash, load_panel, make_features
from strategy_ai.forecast import chronological_split, run_forecast, score
from strategy_ai.scenario import readiness, reserve_scenario

HHS_RENAME = {"facility": "hospital_pk", "week": "collection_week",
              "capacity": "inpatient_beds_7_day_avg",
              "occupied": "inpatient_beds_used_7_day_avg"}


def hhs_frame(sites=3, weeks=40, seed=3):
    return demo_panel(sites, weeks, seed).rename(columns=HHS_RENAME)


class CliTests(unittest.TestCase):
    def run_cli(self, *argv):
        out = StringIO()
        with mock.patch("sys.argv", ["strategy_ai", *map(str, argv)]), redirect_stdout(out):
            cli.main()
        return out.getvalue()

    def test_demo_forecast_study_pipeline(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.run_cli("demo", "--out", root / "fx", "--sites", 4, "--weeks", 60, "--seed", 5)
            for name in ("facility_weeks.csv", "kpis.csv", "theme_markers.csv"):
                self.assertTrue((root / "fx" / name).is_file())
            text = self.run_cli("forecast", "--csv", root / "fx" / "facility_weeks.csv",
                                "--kind", "synthetic_demo", "--out", root / "f", "--quick")
            self.assertIn("synthetic_demo", text)
            self.run_cli("study", "--kpis", root / "fx" / "kpis.csv",
                         "--themes", root / "fx" / "theme_markers.csv",
                         "--kind", "synthetic_demo", "--out", root / "s")
            self.assertTrue((root / "s" / "paired_kpis.csv").is_file())
            with self.assertRaises(FileExistsError):
                self.run_cli("demo", "--out", root / "fx")

    def test_requires_explicit_provenance(self):
        with self.assertRaises(SystemExit), mock.patch("sys.stderr", StringIO()):
            self.run_cli("forecast", "--csv", "x.csv", "--out", "o")


class DataEdgeTests(unittest.TestCase):
    def write(self, frame, root):
        path = Path(root) / "hhs.csv"
        frame.to_csv(path, index=False)
        return path

    def test_hhs_suppression_and_coverage_filter(self):
        frame = hhs_frame()
        frame["inpatient_beds_7_day_coverage"] = 7
        frame["inpatient_beds_used_7_day_coverage"] = 7
        frame.loc[0, "inpatient_beds_used_7_day_avg"] = -999999
        frame.loc[1, "inpatient_beds_used_7_day_coverage"] = 3
        frame.loc[2, "inpatient_beds_7_day_avg"] = 0
        frame.loc[3, "inpatient_beds_used_7_day_avg"] = frame.loc[3, "inpatient_beds_7_day_avg"] + 50
        with tempfile.TemporaryDirectory() as d:
            clean, audit = load_panel(self.write(frame, d), "hhs_historical")
        self.assertEqual(audit["invalid_rows_removed"], 4)
        self.assertEqual(len(clean), len(frame) - 4)
        self.assertEqual(len(audit["coverage_columns_checked"]), 2)
        self.assertTrue((clean.occupied <= clean.capacity).all())
        self.assertEqual(audit["source_url"].split("/")[2], "healthdata.gov")

    def test_missing_columns_and_empty(self):
        with tempfile.TemporaryDirectory() as d:
            path = self.write(hhs_frame().drop(columns=["inpatient_beds_7_day_avg"]), d)
            with self.assertRaisesRegex(ValueError, "Missing required columns"):
                load_panel(path, "hhs_historical")
            bad = hhs_frame()
            bad["inpatient_beds_used_7_day_avg"] = -999999
            with self.assertRaisesRegex(ValueError, "No valid"):
                load_panel(self.write(bad, d), "hhs_historical")
            with self.assertRaises(ValueError):
                load_panel(path, "unknown_source")

    def test_demo_parameter_validation_and_hash(self):
        with self.assertRaises(ValueError):
            demo_panel(1, 100)
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "a.bin"
            p.write_bytes(b"abc")
            self.assertEqual(file_hash(p), "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")

    def test_features_use_only_prior_weeks_and_capacity_lag(self):
        data = demo_panel(2, 30, 1)
        feats = make_features(data)
        row = feats.iloc[5]
        hist = data[(data.facility == row.facility) & (data.week < row.week)].sort_values("week").tail(4)
        self.assertAlmostEqual(row.mean_4, hist.occupied.mean())
        self.assertAlmostEqual(row.lag_1, hist.occupied.iloc[-1])
        self.assertAlmostEqual(row.capacity_lag_1, hist.capacity.iloc[-1])
        self.assertEqual(row.as_of_week, row.week - pd.Timedelta(days=7))

    def test_split_requires_enough_weeks(self):
        frame = make_features(demo_panel(3, 30, 1))
        short = frame[frame.week < frame.week.min() + pd.Timedelta(days=7 * 19)]
        with self.assertRaisesRegex(ValueError, "20"):
            chronological_split(short)

    def test_score_handles_degenerate_targets(self):
        zero = score([0, 0, 0], [1, 1, 1])
        self.assertIsNone(zero["wape"])
        self.assertIsNone(score([5, 5, 5], [5, 5, 5])["r2"])


class AnalysisEdgeTests(unittest.TestCase):
    def test_constant_difference_has_no_t_statistic(self):
        k = demo_kpis(9, 1)
        k["ed_wait_minutes_post"] = k["ed_wait_minutes_pre"] - 5.0
        result, _ = paired_analysis(k)
        row = result[result.metric == "ed_wait_minutes"].iloc[0]
        self.assertTrue(pd.isna(row.p_raw) and pd.isna(row.cohens_dz))
        self.assertTrue(pd.isna(row.p_holm))
        self.assertTrue(result.loc[result.metric != "ed_wait_minutes", "p_holm"].notna().all())

    def test_invalid_inputs_rejected(self):
        k = demo_kpis(9, 1)
        cases = {
            "percentage": k.assign(occupancy_pct_post=120.0),
            "negative": k.assign(ed_wait_minutes_pre=-1.0),
            "nan": k.assign(cancellation_pct_pre=np.nan),
            "maturity": k.assign(maturity=7.0),
            "too_few": k.iloc[:2],
            "missing_metric": k.drop(columns=["admin_cost_index_post"]),
            "no_facility_col": k.drop(columns=["facility"]),
        }
        for name, frame in cases.items():
            with self.subTest(name), self.assertRaises(ValueError):
                paired_analysis(frame)

    def test_holm_rejects_bad_pvalues_and_is_monotone(self):
        for bad in ([1.2], [np.nan], [-0.1]):
            with self.assertRaises(ValueError):
                holm(bad)
        adjusted = holm([.001, .01, .02, .5])
        self.assertTrue(np.all(adjusted <= 1))
        self.assertTrue(np.all(adjusted >= np.array([.001, .01, .02, .5])))

    def test_anova_not_estimated_with_sparse_bands(self):
        k = demo_kpis(9, 2)
        k["maturity"] = 3.5
        _, assoc = paired_analysis(k)
        self.assertIsInstance(assoc["anova"], str)
        self.assertNotIn("slope", assoc)

    def test_theme_validation(self):
        t = demo_themes(6, 1)
        for bad in (t.assign(leadership_support=2), t.iloc[[0, 0]], t.iloc[0:0],
                    t.drop(columns=["training"])):
            with self.assertRaises(ValueError):
                theme_summary(bad)
        with self.assertRaises(ValueError):
            demo_themes(0)

    def test_run_study_rejects_unknown_provenance(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                run_study("k", "t", Path(d) / "o", "tuned_to_paper")


class ScenarioEdgeTests(unittest.TestCase):
    def test_no_gap_needs_no_beds(self):
        res = reserve_scenario(50, 60, 100, .85, 10, 5, 1)
        self.assertEqual(res["additional_beds_hypothetical"], 0)
        self.assertEqual(res["weekly_scenario_net_cost"], 0.0)

    def test_invalid_scenarios(self):
        bad = [(-1, 5, 10, .8, 1, 1, 1), (10, 5, 10, .8, 1, 1, 1), (5, 10, -1, .8, 1, 1, 1),
               (5, 10, 10, 1.2, 1, 1, 1), (5, 10, 10, .8, 1.5, 1, 1), (5, 10, 10, .8, 1, -1, 1),
               (5, 10, 10, .8, 1, 1, -1), (5, float("nan"), 10, .8, 1, 1, 1)]
        for args in bad:
            with self.subTest(args), self.assertRaises(ValueError):
                reserve_scenario(*args)

    def test_readiness_validation_and_score(self):
        self.assertEqual(readiness([2] * 5, False, False, False)["illustrative_score"], 50.0)
        for scores in ([1] * 4, [1, 1, 1, 1, 5], [1, 1, 1, 1, float("nan")]):
            with self.assertRaises(ValueError):
                readiness(scores, True, True, True)
        with self.assertRaises(ValueError):
            readiness([1] * 5, 1, True, True)


class ForecastArtifactTests(unittest.TestCase):
    def test_report_is_strict_json_and_manifest_hashes_match(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            data = root / "d.csv"
            demo_panel(4, 60, 9).to_csv(data, index=False)
            run_forecast(data, root / "r", "synthetic_demo", seed=9, quick=True)
            manifest = json.loads((root / "r" / "manifest.json").read_text())
            self.assertEqual(manifest["source_sha256"], file_hash(data))
            for name, digest in manifest["outputs_sha256"].items():
                self.assertEqual(file_hash(root / "r" / name), digest, name)
            report = json.loads((root / "r" / "report.json").read_text())
            self.assertEqual(report["split"]["train"]["rows"] + report["split"]["validation"]["rows"]
                             + report["split"]["test"]["rows"], report["usable_feature_rows"])
            self.assertEqual(report["unseen_test_facilities"], 0)


if __name__ == "__main__":
    unittest.main()
