"""Chronological one-week-ahead benchmark with a held-out later period."""
import json
import platform
import importlib.metadata
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.ensemble import RandomForestRegressor,HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error,mean_squared_error,r2_score
from sklearn.inspection import permutation_importance
from .data import load_panel,make_features,FEATURES,file_hash

def write_json(path,obj):
    Path(path).write_text(json.dumps(obj,indent=2,allow_nan=False)+"\n")

def chronological_split(frame):
    weeks=sorted(frame.week.unique())
    if len(weeks)<20:raise ValueError("Need at least 20 valid target weeks")
    a=weeks[int(.6*len(weeks))];b=weeks[int(.8*len(weeks))]
    tr=frame[frame.week<a].copy()
    va=frame[(frame.week>=a)&(frame.week<b)].copy()
    te=frame[frame.week>=b].copy()
    if min(len(tr),len(va),len(te))<2:raise ValueError("insufficient split data")
    return tr,va,te

def score(y,p):
    y=np.asarray(y);p=np.asarray(p)
    den=float(np.abs(y).sum())
    return {"mae_beds":float(mean_absolute_error(y,p)),
            "rmse_beds":float(np.sqrt(mean_squared_error(y,p))),
            "wape":float(np.abs(y-p).sum()/den) if den>0 else None,
            "r2":float(r2_score(y,p)) if len(y)>=2 and np.var(y)>0 else None}

def candidates(seed,quick):
    return {"persistence":None,
        "ridge":make_pipeline(StandardScaler(),Ridge(alpha=10.)),
        "rf":RandomForestRegressor(n_estimators=30 if quick else 250,min_samples_leaf=5,
                     random_state=seed,n_jobs=1),
        "hist_gb":HistGradientBoostingRegressor(max_iter=25 if quick else 150,
                 max_leaf_nodes=15,l2_regularization=1,random_state=seed)}

def predict(est,frame):
    pred=frame.lag_1.to_numpy() if est is None else est.predict(frame[FEATURES])
    return np.maximum(pred,0)

def report_split(x):
    return {"rows":len(x),"facilities":int(x.facility.nunique()),
            "first_target_week":str(x.week.min().date()),"last_target_week":str(x.week.max().date())}

def run_forecast(csv,out,kind,seed=42,quick=False):
    out=Path(out)
    if out.exists():raise FileExistsError(f"Choose new output directory: {out}")
    panel,audit=load_panel(csv,kind); frame=make_features(panel)
    tr,va,te=chronological_split(frame)
    models=candidates(seed,quick); validation={}; val_predictions={}
    for name,est in models.items():
        if est is not None:est.fit(tr[FEATURES],tr.occupied)
        p=predict(est,va);val_predictions[name]=p;validation[name]=score(va.occupied,p)
    selected=min(validation,key=lambda k:validation[k]["mae_beds"])
    # Validation used for model selection and an empirical residual radius:
    # no finite-sample/conformal guarantee under temporal dependence.
    q=float(np.quantile(np.abs(va.occupied.to_numpy()-val_predictions[selected]),.90,method="higher"))
    all_test={}; pred={}
    for name,est in models.items():
        pred[name]=predict(est,te);all_test[name]=score(te.occupied,pred[name])
    p=pred[selected];lower=np.maximum(0,p-q);upper=p+q
    data=te[["facility","week","as_of_week","occupied","capacity_lag_1"]].copy()
    data["forecast"]=p;data["lower"]=lower;data["upper"]=upper
    data["persistence"]=pred["persistence"]
    data["error"]=data.occupied-data.forecast
    data["within_interval"]=data.occupied.between(data.lower,data.upper)
    data["observed_week_change"]=data.occupied-pred["persistence"]
    sites=[]
    for site,g in data.groupby("facility"):
        sites.append({"facility":site,"rows":len(g),**score(g.occupied,g.forecast),
                      "interval_coverage":float(g.within_interval.mean())})
    site_frame=pd.DataFrame(sites)
    est=models[selected]
    if est is None:
        importance=pd.DataFrame({"feature":FEATURES,"mean_mae_increase":[0.]*len(FEATURES),"std":[0.]*len(FEATURES)})
        importance["note"]="No permutation test: persistence uses lag_1 by definition."
    else:
        # This is validation set diagnostic only, not causal attribution.
        result=permutation_importance(est,va[FEATURES],va.occupied,
              scoring="neg_mean_absolute_error",n_repeats=3 if quick else 10,random_state=seed,n_jobs=1)
        importance=pd.DataFrame({"feature":FEATURES,"mean_mae_increase":result.importances_mean,
            "std":result.importances_std,"note":"Validation-only marginal permutation importance; correlated features complicate interpretation."})
        importance=importance.sort_values("mean_mae_increase",ascending=False)
    out.mkdir(parents=True,exist_ok=False)
    data.to_csv(out/"test_predictions.csv",index=False)
    site_frame.to_csv(out/"site_metrics.csv",index=False)
    importance.to_csv(out/"validation_importance.csv",index=False)
    metrics=pd.DataFrame([{"model":n,"split":split,**m} for split,table in
        [("validation",validation),("test",all_test)] for n,m in table.items()])
    metrics.to_csv(out/"metrics.csv",index=False)
    # Plot one deterministic site rather than a misleading changing-cohort total.
    site=sorted(data.facility.unique())[0];g=data[data.facility==site].sort_values("week")
    fig,ax=plt.subplots(figsize=(9,4.5));ax.plot(g.week,g.occupied,label="Observed weekly average")
    ax.plot(g.week,g.forecast,label="Forecast")
    ax.fill_between(g.week,g.lower,g.upper,alpha=.2,label="Empirical residual band")
    ax.set(ylabel="Occupied inpatient beds (weekly average)",title=f"{kind} | held-out example site")
    ax.legend();fig.autofmt_xdate();fig.tight_layout();fig.savefig(out/"forecast.png",dpi=160);plt.close(fig)
    fig,ax=plt.subplots(figsize=(7,4));ax.hist(data.error,bins=25,color="#376F9F")
    ax.axvline(0,color="black",linestyle="--");ax.set(xlabel="Observed minus forecast (beds)",ylabel="Facility-weeks",title="Holdout forecast residuals")
    fig.tight_layout();fig.savefig(out/"residuals.png",dpi=160);plt.close(fig)
    report={"data_kind":kind,"audit":audit,"usable_feature_rows":len(frame),"feature_rows_dropped":len(panel)-len(frame),
              "features":FEATURES,"split":{"train":report_split(tr),"validation":report_split(va),"test":report_split(te)},
              "unseen_test_facilities":int(len(set(te.facility)-set(tr.facility))),"selected_model":selected,
              "selection_rule":"lowest validation MAE; train-period fit only",
              "validation_metrics":validation,"holdout_metrics":all_test,
              "macro_site_mae":float(site_frame.mae_beds.mean()),
              "validation_radius_beds":q,"holdout_empirical_coverage":float(data.within_interval.mean()),
              "seed":seed,"quick":quick,"warnings":[
                "Research hindcast, not a live capacity tool: actual publication/reporting delays and revisions need a separate as-of audit.",
                "Validation residual radius is descriptive, not guaranteed statistical coverage.",
                "Results reflect reported occupied beds, not unmet demand, staffing requirements or AI causal impact.",
                "Archived HHS data describe historical pandemic-era facility reporting; not the study's source data.",
                "No patient-level or clinical decisions; all demo records are artificial."]}
    write_json(out/"report.json",report)
    write_json(out/"manifest.json",{"created_utc":datetime.now(timezone.utc).isoformat(),
        "python":platform.python_version(),"dependencies":{p:importlib.metadata.version(p) for p in ["numpy","pandas","scikit-learn","scipy","matplotlib"]},
        "source_sha256":audit["source_sha256"],"data_kind":kind,"seed":seed,"quick":quick,
        "split":report["split"],"outputs_sha256":{p.name:file_hash(p) for p in out.iterdir() if p.is_file()}})
    return report
