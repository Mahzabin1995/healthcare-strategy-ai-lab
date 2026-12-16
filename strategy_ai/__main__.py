import argparse
from pathlib import Path
from .data import demo_panel
from .analysis import demo_kpis,demo_themes,run_study
from .forecast import run_forecast

def main():
    p=argparse.ArgumentParser(description="Healthcare strategic analytics research companion")
    s=p.add_subparsers(dest="cmd",required=True)
    d=s.add_parser("demo");d.add_argument("--out",type=Path,required=True);d.add_argument("--sites",type=int,default=9)
    d.add_argument("--weeks",type=int,default=120);d.add_argument("--seed",type=int,default=42)
    d.add_argument("--kpi-sites",type=int,default=9,help="fictional paired KPI rows, independent of --sites")
    f=s.add_parser("forecast");f.add_argument("--csv",type=Path,required=True);f.add_argument("--out",type=Path,required=True)
    f.add_argument("--kind",choices=["synthetic_demo","hhs_historical"],required=True)
    f.add_argument("--seed",type=int,default=42);f.add_argument("--quick",action="store_true")
    m=s.add_parser("study");m.add_argument("--kpis",type=Path,required=True);m.add_argument("--themes",type=Path,required=True)
    m.add_argument("--out",type=Path,required=True);m.add_argument("--kind",choices=["synthetic_demo","authorized_aggregate"],required=True)
    a=p.parse_args()
    if a.cmd=="demo":
        panel=demo_panel(a.sites,a.weeks,a.seed);kpis=demo_kpis(a.kpi_sites,a.seed);themes=demo_themes(18,a.seed)
        a.out.mkdir(parents=True,exist_ok=False)
        panel.to_csv(a.out/"facility_weeks.csv",index=False);kpis.to_csv(a.out/"kpis.csv",index=False)
        themes.to_csv(a.out/"theme_markers.csv",index=False)
        print("Generated independent artificial fixtures; no original study records.")
    elif a.cmd=="forecast":
        r=run_forecast(a.csv,a.out,a.kind,a.seed,a.quick)
        print(f"{r['data_kind']}: validation-selected model {r['selected_model']}; outputs {a.out}")
    else:run_study(a.kpis,a.themes,a.out,a.kind)

if __name__=="__main__":main()
