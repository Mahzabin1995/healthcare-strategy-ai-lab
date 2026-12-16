"""Illustrative capacity arithmetic, never a real staffing/triage recommendation."""
import math

def reserve_scenario(mean_forecast,upper_forecast,last_capacity,target_utilization,max_extra,
                     incremental_cost,offset_per_extra):
    values=[mean_forecast,upper_forecast,last_capacity,target_utilization,max_extra,
            incremental_cost,offset_per_extra]
    if not all(math.isfinite(float(x)) for x in values):raise ValueError("values must be finite")
    if (mean_forecast<0 or upper_forecast<mean_forecast or last_capacity<0
            or not 0<target_utilization<=1 or int(max_extra)!=max_extra or max_extra<0
            or incremental_cost<0 or offset_per_extra<0):
        raise ValueError("invalid scenario inputs")
    needed=math.ceil(upper_forecast/target_utilization)
    baseline=math.floor(last_capacity)
    gap=max(0,needed-baseline)
    added=min(int(max_extra),gap)
    return {"required_capacity_hypothetical":needed,"baseline_capacity_hypothetical":baseline,
            "additional_beds_hypothetical":added,"remaining_gap_hypothetical":gap-added,
            "weekly_scenario_net_cost":float(added*(incremental_cost-offset_per_extra)),
            "assumptions":"User-set illustrative target, last known capacity and per-bed weekly cost/offset; not measured savings or operational guidance."}

def readiness(scores,privacy_review,model_validation,clinical_ops_approval):
    if len(scores)!=5 or any(not math.isfinite(float(v)) or not 0<=v<=4 for v in scores):
        raise ValueError("five rubric scores from 0 to 4 required")
    if not all(isinstance(v,bool) for v in [privacy_review,model_validation,clinical_ops_approval]):
        raise ValueError("governance gates must be booleans")
    return {"illustrative_score":sum(scores)/20*100,
            "review_status":"requires_human_review" if all([privacy_review,model_validation,clinical_ops_approval]) else "blocked",
            "note":"Subjective equal-weight rubric, not validated, not permission to deploy."}
