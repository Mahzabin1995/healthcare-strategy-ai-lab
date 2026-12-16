"""Facility-week data and strictly historical lag construction."""
from pathlib import Path
import hashlib
import numpy as np
import pandas as pd

HHS_URL="https://healthdata.gov/Hospital/COVID-19-Reported-Patient-Impact-and-Hospital-Capa/anag-cw7u"
HHS_MAP={"hospital_pk":"facility","collection_week":"week",
         "inpatient_beds_7_day_avg":"capacity","inpatient_beds_used_7_day_avg":"occupied"}
COLS=["facility","week","capacity","occupied"]
FEATURES=["lag_1","lag_2","lag_4","mean_4","std_4","capacity_lag_1",
          "occupancy_lag_1","season_sin","season_cos"]

def file_hash(path):
    digest=hashlib.sha256()
    with open(path,"rb") as f:
        for chunk in iter(lambda:f.read(1<<20),b""):digest.update(chunk)
    return digest.hexdigest()

def demo_panel(sites=9,weeks=120,seed=42):
    """Artificial facility-week fixture; not original study observations."""
    if sites<2 or weeks<30: raise ValueError("need at least 2 sites and 30 weeks")
    rng=np.random.default_rng(seed); records=[]
    dates=pd.date_range("2021-01-03",periods=weeks,freq="7D")
    for i in range(sites):
        cap=float(rng.integers(80,350)); state=.70+rng.uniform(-.05,.05)
        for k,date in enumerate(dates):
            state=.70+.60*(state-.70)+.06*np.sin(2*np.pi*k/52)+rng.normal(0,.025)
            c=cap+float(rng.integers(-5,6)); occupied=np.clip(c*state,0,c)
            records.append((f"DEMO-{i+1:02}",date,c,round(occupied,2)))
    return pd.DataFrame(records,columns=COLS)

def load_panel(path,kind):
    path=Path(path)
    if kind not in {"synthetic_demo","hhs_historical"}: raise ValueError("Explicit provenance required")
    mapping=HHS_MAP if kind=="hhs_historical" else {c:c for c in COLS}
    cover=["inpatient_beds_7_day_coverage","inpatient_beds_used_7_day_coverage"] if kind=="hhs_historical" else []
    raw=pd.read_csv(path,dtype=str,usecols=lambda c:c in mapping or c in cover)
    if not set(mapping)<=set(raw):raise ValueError(f"Missing required columns: {sorted(set(mapping)-set(raw))}")
    df=raw.rename(columns=mapping).copy();before=len(df)
    df=df.drop_duplicates();dup=before-len(df)
    df["facility"]=df.facility.str.strip()
    df["week"]=pd.to_datetime(df.week,errors="coerce",utc=True).dt.tz_convert(None).dt.normalize()
    for c in ("capacity","occupied"):
        df[c]=pd.to_numeric(df[c],errors="coerce").replace([np.inf,-np.inf],np.nan)
    unique=df[df.facility.notna() & df.week.notna()]
    if unique.duplicated(["facility","week"]).any():
        raise ValueError("Conflicting records for one facility-week; resolve source revisions explicitly")
    valid=(df.facility.notna() & df.facility.ne("") & df.week.notna() &
           df.capacity.gt(0) & df.occupied.ge(0) & df.occupied.le(df.capacity))
    available=[c for c in cover if c in df]
    for c in available: valid &= pd.to_numeric(df[c],errors="coerce").eq(7)
    clean=df.loc[valid,COLS].sort_values(["facility","week"]).reset_index(drop=True)
    if clean.empty:raise ValueError("No valid facility-week records")
    audit={"kind":kind,"source_sha256":file_hash(path),"raw_rows":before,
           "exact_duplicates_removed":dup,"invalid_rows_removed":int((~valid).sum()),
           "valid_rows":len(clean),"facility_count":int(clean.facility.nunique()),
           "min_week":str(clean.week.min().date()),"max_week":str(clean.week.max().date()),
           "coverage_columns_checked":available,
           "source_url":HHS_URL if kind=="hhs_historical" else None}
    return clean,audit

def make_features(df):
    """Target at week t; only exact t-1..t-4 observations used for features."""
    data=df[COLS].copy(); data.week=pd.to_datetime(data.week)
    if data.duplicated(["facility","week"]).any():raise ValueError("duplicate facility-week")
    base=data.sort_values(["facility","week"]).reset_index(drop=True)
    base["as_of_week"]=base.week-pd.Timedelta(days=7)
    for lag in range(1,5):
        prior=data[["facility","week","occupied","capacity"]].copy()
        prior.week=prior.week+pd.Timedelta(days=7*lag)
        prior=prior.rename(columns={"occupied":f"lag_{lag}","capacity":f"capacity_lag_{lag}"})
        base=base.merge(prior,on=["facility","week"],how="left",validate="one_to_one")
    lagcols=[f"lag_{i}" for i in range(1,5)]
    base["mean_4"]=base[lagcols].mean(axis=1,skipna=False)
    base["std_4"]=base[lagcols].std(axis=1,skipna=False,ddof=0)
    base["occupancy_lag_1"]=base.lag_1/base.capacity_lag_1
    angle=2*np.pi*base.week.dt.dayofyear/365.25
    base["season_sin"]=np.sin(angle);base["season_cos"]=np.cos(angle)
    base=base.dropna(subset=FEATURES+lagcols+["occupied"]).copy()
    return base[["facility","week","as_of_week","occupied"]+FEATURES].sort_values(["week","facility"]).reset_index(drop=True)
