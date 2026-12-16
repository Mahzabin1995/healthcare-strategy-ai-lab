"""Runtime check of dashboard.py with Streamlit's headless AppTest (skipped if Streamlit is absent)."""
import os
import sys
import tempfile
import unittest
from pathlib import Path

try:
    from streamlit.testing.v1 import AppTest
except ImportError:  # dashboard extras not installed
    AppTest = None

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipIf(AppTest is None, "streamlit not installed")
class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.cwd = os.getcwd()
        self.addCleanup(os.chdir, self.cwd)
        sys.path.insert(0, str(ROOT))
        self.addCleanup(sys.path.remove, str(ROOT))
        os.chdir(self.tmp.name)

    def build_runs(self):
        from strategy_ai.analysis import demo_kpis, demo_themes, run_study
        from strategy_ai.data import demo_panel
        from strategy_ai.forecast import run_forecast
        root = Path(self.tmp.name)
        demo_panel(5, 60, 3).to_csv(root / "p.csv", index=False)
        demo_kpis(9, 3).to_csv(root / "k.csv", index=False)
        demo_themes(18, 3).to_csv(root / "t.csv", index=False)
        run_forecast(root / "p.csv", root / "runs" / "forecast", "synthetic_demo", 3, True)
        run_study(root / "k.csv", root / "t.csv", root / "runs" / "mixed", "synthetic_demo")

    def test_empty_state_shows_guidance_without_error(self):
        at = AppTest.from_file(str(ROOT / "dashboard.py"), default_timeout=60).run()
        self.assertFalse(at.exception)
        self.assertGreaterEqual(len(at.info), 2)
        self.assertTrue(any("Historical/synthetic" in w.value for w in at.warning))

    def test_with_runs_all_tabs_render_and_gate_blocks(self):
        self.build_runs()
        at = AppTest.from_file(str(ROOT / "dashboard.py"), default_timeout=120).run()
        self.assertFalse(at.exception)
        self.assertEqual(len(at.tabs), 3)
        self.assertEqual({m.label for m in at.metric},
                         {"Held-out MAE (beds)", "RMSE (beds)", "Empirical band coverage"})
        self.assertGreaterEqual(len(at.dataframe), 3)
        blocked = [j for j in at.json if "blocked" in str(j.value)]
        self.assertTrue(blocked, "readiness gate must start blocked")
        for box in at.checkbox:
            box.check()
        at.run()
        self.assertFalse(at.exception)
        self.assertTrue(any("requires_human_review" in str(j.value) for j in at.json))
        self.assertFalse(any("deploy" in str(j.value).lower() and "approved" in str(j.value).lower()
                             for j in at.json))


if __name__ == "__main__":
    unittest.main()
