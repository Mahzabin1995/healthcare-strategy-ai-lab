"""Local-only dashboard for approved research artifacts. Not a live hospital system."""
from pathlib import Path
import json
import pandas as pd
import streamlit as st
from strategy_ai.scenario import reserve_scenario,readiness

st.set_page_config(page_title="Healthcare strategy AI research lab",layout="wide")
st.title("Healthcare Strategy AI Research Lab")
st.warning("Historical/synthetic facility-level research only. No clinical care, staffing, triage, financial or deployment decisions.")
root=Path("runs")
root.mkdir(exist_ok=True)
runs=[d for d in sorted(root.iterdir()) if d.is_dir() and not d.is_symlink()]
tab1,tab2,tab3=st.tabs(["Forecast and review","Mixed-methods evidence","Governance readiness"])
with tab1:
    choices=[d.name for d in runs if (d/"report.json").is_file() and (d/"test_predictions.csv").is_file()]
    if not choices:st.info("Generate a forecast run first using the README instructions.")
    else:
        d=root/st.selectbox("Research run",choices)
        r=json.loads((d/"report.json").read_text());m=r["holdout_metrics"][r["selected_model"]]
        st.caption(f"{r['data_kind']} | validation-selected {r['selected_model']} | later target weeks")
        a,b,c=st.columns(3)
        a.metric("Held-out MAE (beds)",f"{m['mae_beds']:.2f}");b.metric("RMSE (beds)",f"{m['rmse_beds']:.2f}")
        c.metric("Empirical band coverage",f"{r['holdout_empirical_coverage']:.1%}")
        st.dataframe(pd.read_csv(d/"metrics.csv"),hide_index=True)
        df=pd.read_csv(d/"test_predictions.csv",dtype={"facility":str},parse_dates=["week"])
        site=st.selectbox("Historical example facility",sorted(df.facility.unique()))
        g=df[df.facility==site].sort_values("week")
        st.line_chart(g.set_index("week")[["occupied","forecast","lower","upper"]])
        st.caption("Empirical validation-residual interval; coverage is not guaranteed.")
        st.dataframe(pd.read_csv(d/"validation_importance.csv"),hide_index=True)
        st.subheader("Hypothetical reserve capacity calculation")
        last=g.iloc[-1]
        st.write(f"Example target week: {last.week.date()}. Based on that historical hindcast, not a future live prediction.")
        u=st.slider("Illustrative utilization fraction",.50,1.,.85,.05)
        lim=st.number_input("Hypothetical limit on additional beds",0,1000,20)
        cost=st.number_input("Assumed cost per added bed per week (abstract currency units)",0.,1000000.,100.)
        offset=st.number_input("Assumed offset per added bed per week (abstract currency units)",0.,1000000.,0.)
        st.json(reserve_scenario(float(last.forecast),float(last.upper),float(last.capacity_lag_1),u,lim,cost,offset))
with tab2:
    choices=[d.name for d in runs if (d/"study_manifest.json").is_file() and (d/"paired_kpis.csv").is_file()]
    if not choices:st.info("Run the study command on artificial or approved aggregate data.")
    else:
        d=root/st.selectbox("Mixed-methods run",choices)
        st.caption(json.loads((d/"study_manifest.json").read_text())["data_kind"])
        k=pd.read_csv(d/"paired_kpis.csv")
        st.dataframe(k,hide_index=True);st.caption("Different units; never combine KPI magnitudes in one aggregate score.")
        t=pd.read_csv(d/"theme_summary.csv")
        st.bar_chart(t.set_index("theme")[["share"]])
        st.caption("Coded theme prevalence is not itself thematic interpretation or testimony.")
        st.json(json.loads((d/"association.json").read_text()))
with tab3:
    st.caption("Subjective readiness rubric: 0 = absent, 4 = well evidenced. Equal weights are a design assumption.")
    scores=[st.slider(name,0,4,0,key=name) for name in
        ["Interoperability","Data governance","Security","Workforce preparation","Executive sponsorship"]]
    privacy=st.checkbox("Privacy assessment documented")
    validation=st.checkbox("Independent technical validation documented")
    oversight=st.checkbox("Clinical/operations oversight documented")
    st.json(readiness(scores,privacy,validation,oversight))
