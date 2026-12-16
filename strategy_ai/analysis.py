"""Mixed-methods research scaffold, independent of original study data."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
from .forecast import write_json

METRICS={"occupancy_pct":"higher is not necessarily better",
         "ed_wait_minutes":"lower","cancellation_pct":"lower","admin_cost_index":"lower"}
THEMES=["leadership_support","it_integration","data_governance","staff_resistance","training","human_review"]

def demo_kpis(n=9,seed=42):
    if n<6:raise ValueError("need six or more fictional sites")
    rng=np.random.default_rng(seed)
    d={"facility":[f"DEMO-{i+1:02}" for i in range(n)],"maturity":rng.uniform(1,4,n)}
    for metric,base,change,noise in [
        ("occupancy_pct",75,3,5),("ed_wait_minutes",55,-5,8),
        ("cancellation_pct",15,-2,2),("admin_cost_index",100,-4,4)]:
        d[f"{metric}_pre"]=np.maximum(1,base+rng.normal(0,noise,n))
        d[f"{metric}_post"]=np.maximum(0,d[f"{metric}_pre"]+change+rng.normal(0,noise*.5,n))
    return pd.DataFrame(d)

def holm(pvalues):
    p=np.asarray(pvalues,dtype=float)
    if not np.isfinite(p).all() or not ((p>=0)&(p<=1)).all():raise ValueError("invalid p-values")
    order=np.argsort(p); adjusted=np.minimum(1,np.maximum.accumulate((len(p)-np.arange(len(p)))*p[order]))
    out=np.empty_like(p);out[order]=adjusted
    return out

def paired_analysis(frame):
    if not {"facility","maturity"}<=set(frame):raise ValueError("required facility and maturity")
    if frame.facility.isna().any() or frame.facility.duplicated().any() or len(frame)<3:
        raise ValueError("need at least three distinct complete paired institutions")
    rows=[]
    for metric,direction in METRICS.items():
        names=[f"{metric}_pre",f"{metric}_post"]
        if not set(names)<=set(frame):raise ValueError(f"missing values for {metric}")
        values=frame[names].apply(pd.to_numeric,errors="coerce").to_numpy(dtype=float)
        if not np.isfinite(values).all() or (values<0).any():raise ValueError("invalid/missing paired values")
        if metric.endswith("_pct") and (values>100).any():raise ValueError("percentage above 100")
        a,b=values.T;delta=b-a;n=len(delta);mean=float(delta.mean());sd=float(delta.std(ddof=1))
        # Constant paired differences do not support finite t statistics/effect sizes.
        if sd<=1e-12:t_stat=None;p=None;lo=None;hi=None;dz=None
        else:
            t_stat,p=map(float,stats.ttest_rel(b,a));q=float(stats.t.ppf(.975,n-1))
            radius=q*sd/np.sqrt(n);lo=mean-radius;hi=mean+radius;dz=mean/sd
        rows.append({"metric":metric,"n_pairs":n,"pre_mean":float(a.mean()),"post_mean":float(b.mean()),
                     "mean_paired_change":mean,"ci_low":lo,"ci_high":hi,"t_stat":t_stat,"p_raw":p,
                     "cohens_dz":dz,"direction_note":direction})
    result=pd.DataFrame(rows);result["p_holm"]=np.nan
    valid=result.p_raw.notna()
    if valid.any():result.loc[valid,"p_holm"]=holm(result.loc[valid,"p_raw"])
    m=pd.to_numeric(frame.maturity,errors="coerce").to_numpy()
    # Exploratory relationship between IT maturity and administrative cost index change.
    change=-1*(pd.to_numeric(frame.admin_cost_index_post)-pd.to_numeric(frame.admin_cost_index_pre)).to_numpy()
    if not np.isfinite(m).all() or not ((m>=0)&(m<=4)).all():raise ValueError("maturity must be 0..4")
    assoc={"n_facilities":len(m),"outcome":"decrease in admin cost index (pre - post)",
           "interpretation":"Exploratory association; no causal inference, small sample and unmeasured confounding."}
    if np.var(m)>0 and np.var(change)>0:
        r=stats.linregress(m,change);assoc.update({"slope":float(r.slope),"r_squared":float(r.rvalue**2),
             "p_unadjusted_exploratory":float(r.pvalue)})
    groups=[change[m<2],change[(m>=2)&(m<3)],change[m>=3]]
    if all(len(g)>=2 for g in groups) and any(np.var(g)>0 for g in groups):
        f,p=stats.f_oneway(*groups);assoc["anova"]={"group_sizes":[len(g) for g in groups],
            "f":float(f),"p_unadjusted_exploratory":float(p),"bands":"[0,2), [2,3), [3,4]"}
    else:assoc["anova"]="Not estimated: insufficient variation or observations by maturity band."
    return result,assoc

def demo_themes(n=18,seed=42):
    """Generated binary examples, not interviews, quotes or researcher-coded data."""
    if n<1:raise ValueError("need positive fixture size")
    rng=np.random.default_rng(seed); data={"respondent_id":[f"FICTIONAL-{i+1:02}" for i in range(n)]}
    for c in THEMES:data[c]=rng.integers(0,2,n)
    return pd.DataFrame(data)

def theme_summary(frame):
    if not set(["respondent_id"]+THEMES)<=set(frame):raise ValueError("missing theme columns")
    if frame.empty or frame.respondent_id.isna().any() or frame.respondent_id.duplicated().any():
        raise ValueError("one anonymized row per respondent required")
    tall=[]
    for theme in THEMES:
        x=pd.to_numeric(frame[theme],errors="coerce")
        if not x.isin([0,1]).all():raise ValueError("theme markers must be complete binary values")
        tall.append({"theme":theme,"respondents":int(x.sum()),"denominator":len(x),"share":float(x.mean())})
    return pd.DataFrame(tall)

def run_study(kpis,themes,out,kind):
    """Only use artificial data or authorized anonymized aggregates; never transcripts."""
    from .data import file_hash
    if kind not in {"synthetic_demo","authorized_aggregate"}:raise ValueError("explicit provenance required")
    out=Path(out)
    if out.exists():raise FileExistsError(out)
    result,association=paired_analysis(pd.read_csv(kpis))
    theme=theme_summary(pd.read_csv(themes))
    out.mkdir(parents=True,exist_ok=False)
    result.to_csv(out/"paired_kpis.csv",index=False);theme.to_csv(out/"theme_summary.csv",index=False)
    write_json(out/"association.json",association)
    write_json(out/"study_manifest.json",{"data_kind":kind,"kpis_sha256":file_hash(kpis),"themes_sha256":file_hash(themes),
             "warning":"Independent site-level paired observations assumed. Before-after and theme counts do not establish causality. No original paper interviews or observations included."})
