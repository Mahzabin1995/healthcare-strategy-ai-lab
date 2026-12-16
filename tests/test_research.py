import unittest
import tempfile
import json
from pathlib import Path
import numpy as np
import pandas as pd
from strategy_ai.data import demo_panel, load_panel, make_features
from strategy_ai.forecast import chronological_split, run_forecast
from strategy_ai.analysis import demo_kpis, paired_analysis, holm, demo_themes, theme_summary, run_study
from strategy_ai.scenario import reserve_scenario, readiness

class DataTests(unittest.TestCase):
    def test_fixture_reproducible(self):
        pd.testing.assert_frame_equal(demo_panel(4,50,7),demo_panel(4,50,7))
    def test_validate_and_missing(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"data.csv"; x=demo_panel(4,50,7)
            x.loc[0,"occupied"]=-999999
            pd.concat([x,x.iloc[[1]]]).to_csv(p,index=False)
            df,audit=load_panel(p,"synthetic_demo")
            self.assertEqual(audit["exact_duplicates_removed"],1)
            self.assertEqual(audit["invalid_rows_removed"],1)
            self.assertTrue((df.occupied>=0).all())
            pd.concat([x,x.iloc[[1]].assign(occupied=5)]).to_csv(p,index=False)
            with self.assertRaises(ValueError): load_panel(p,"synthetic_demo")
    def test_hhs_adapter(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"data.csv"
            demo_panel(3,50,13).rename(columns={"facility":"hospital_pk","week":"collection_week",
                "capacity":"inpatient_beds_7_day_avg","occupied":"inpatient_beds_used_7_day_avg"}).to_csv(p,index=False)
            df,audit=load_panel(p,"hhs_historical")
            self.assertEqual(len(df),150)
            self.assertEqual(audit["kind"],"hhs_historical")
    def test_features_no_future_and_gap(self):
        data=demo_panel(3,50,7); feat=make_features(data)
        target=feat.iloc[0]
        self.assertLess(target.as_of_week,target.week)
        mutated=data.copy()
        mutated.loc[(mutated.facility==target.facility)&(mutated.week>=target.week),"occupied"]=0
        after=make_features(mutated)
        row=after[(after.facility==target.facility)&(after.week==target.week)].iloc[0]
        self.assertEqual(target.lag_1,row.lag_1)
        self.assertEqual(target.mean_4,row.mean_4)
        self.assertEqual(row.occupied,0)
        gap=data.drop(data[(data.facility==target.facility)&(data.week==target.as_of_week)].index)
        result=make_features(gap)
        self.assertFalse(((result.facility==target.facility)&(result.week==target.week)).any())
    def test_time_split(self):
        tr,va,te=chronological_split(make_features(demo_panel(4,50,7)))
        self.assertLess(tr.week.max(),va.week.min())
        self.assertLess(va.week.max(),te.week.min())
        self.assertFalse(set(tr.week)&set(te.week))

class AnalysisTests(unittest.TestCase):
    def test_holm(self):
        np.testing.assert_allclose(holm([.01,.04,.03]),[.03,.06,.06])
    def test_paired(self):
        k=demo_kpis(9,7); result,assoc=paired_analysis(k)
        self.assertEqual(len(result),4)
        self.assertEqual(set(result.n_pairs),{9})
        self.assertTrue(result.p_holm.between(0,1).all())
        self.assertEqual(assoc["n_facilities"],9)
        with self.assertRaises(ValueError): paired_analysis(pd.concat([k,k.iloc[:1]]))
    def test_theme_counts(self):
        f=demo_themes(18,7); out=theme_summary(f)
        self.assertTrue(out.respondents.between(0,18).all())
        self.assertTrue(out.share.between(0,1).all())
        self.assertEqual(set(out.denominator),{18})
    def test_scenario_governance(self):
        res=reserve_scenario(90,110,100,.8,20,10,2)
        self.assertEqual(res["additional_beds_hypothetical"],20)
        self.assertEqual(res["remaining_gap_hypothetical"],18)
        self.assertEqual(res["weekly_scenario_net_cost"],160)
        with self.assertRaises(ValueError): reserve_scenario(10,20,15,0,3,10,2)
        self.assertEqual(readiness([4,4,4,4,4],True,False,True)["review_status"],"blocked")
        self.assertEqual(readiness([4,4,4,4,4],True,True,True)["review_status"],"requires_human_review")

class IntegrationTests(unittest.TestCase):
    def test_study_outputs(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            k=root/"k.csv"; t=root/"t.csv"
            demo_kpis(9,13).to_csv(k,index=False);demo_themes(18,13).to_csv(t,index=False)
            run_study(k,t,root/"mixed","synthetic_demo")
            for f in ["paired_kpis.csv","theme_summary.csv","association.json","study_manifest.json"]:
                self.assertTrue((root/"mixed"/f).is_file())
            self.assertEqual(json.loads((root/"mixed"/"study_manifest.json").read_text())["data_kind"],"synthetic_demo")
            self.assertEqual(len(pd.read_csv(root/"mixed"/"paired_kpis.csv")),4)
            with self.assertRaises(FileExistsError):run_study(k,t,root/"mixed","synthetic_demo")

    def test_forecast_outputs(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); p=root/"data.csv"; demo_panel(5,60,13).to_csv(p,index=False)
            r=run_forecast(p,root/"run","synthetic_demo",seed=13,quick=True)
            self.assertIn(r["selected_model"],["persistence","ridge","rf","hist_gb"])
            self.assertEqual(set(r["holdout_metrics"]),{"persistence","ridge","rf","hist_gb"})
            for f in ["report.json","manifest.json","metrics.csv","test_predictions.csv","forecast.png",
                      "residuals.png","validation_importance.csv","site_metrics.csv"]:
                self.assertTrue((root/"run"/f).is_file(),f)
            pred=pd.read_csv(root/"run"/"test_predictions.csv")
            self.assertTrue((pred.lower<=pred.forecast).all())
            self.assertTrue((pred.upper>=pred.forecast).all())
            self.assertEqual(json.loads((root/"run"/"report.json").read_text())["data_kind"],"synthetic_demo")
            with self.assertRaises(FileExistsError):run_forecast(p,root/"run","synthetic_demo",quick=True)

if __name__=="__main__":unittest.main()
