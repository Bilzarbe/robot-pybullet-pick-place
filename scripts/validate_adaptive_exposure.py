"""Validate feedback control on different synthetic geometries and stop cases."""
from dataclasses import replace
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
import pybullet as p
from adaptive_exposure import AdaptiveExposure,Scenario,TissueConfig

out = ROOT/"results/appendix-adaptive"
out.mkdir(parents=True,exist_ok=True)
base = TissueConfig()
cases = [
    ("nominal",base,Scenario(),{},True,None),
    ("mirrored-obstacle",base,Scenario(protected_side=1),{},True,None),
    ("rotated-positive",replace(base,spring_n_per_m=1.5),
     Scenario(yaw_deg=30,translate_x_m=0.001,translate_y_m=-0.001,target_along_m=0.002,
              target_across_m=-0.0008,protected_side=1,camera_offset_x_m=0.006),{},True,None),
    ("rotated-negative",replace(base,spring_n_per_m=2.1),
     Scenario(yaw_deg=-25,translate_x_m=-0.001,translate_y_m=0.001,target_along_m=-0.002,
              target_across_m=0.0008,protected_side=-1,camera_offset_y_m=-0.006),{},True,None),
    ("heldout-positive",replace(base,spring_n_per_m=1.65),
     Scenario(yaw_deg=12,translate_x_m=0.002,translate_y_m=0.002,target_along_m=0.004,
              target_across_m=0.0011,protected_side=-1,camera_offset_x_m=-0.008,camera_offset_y_m=0.008),{},True,None),
    ("heldout-negative",replace(base,spring_n_per_m=1.95),
     Scenario(yaw_deg=-33,translate_x_m=-0.002,translate_y_m=-0.002,target_along_m=-0.003,
              target_across_m=-0.0011,protected_side=1,camera_offset_x_m=0.008,camera_offset_y_m=-0.004),{},True,None),
    ("operator-stop",base,Scenario(yaw_deg=-20,protected_side=1),{"stop_at":0.3},False,"scripted_operator_stop"),
    ("no-grip",base,Scenario(yaw_deg=25),{"no_grip":True},False,"grasp_not_established"),
    ("outside-domain",base,Scenario(yaw_deg=60),{},False,"outside_synthetic_domain"),
]
summary = {"measured_at_utc":datetime.now(timezone.utc).isoformat(),"expected_cases":len(cases),
           "completed":False,"all_passed":False,"cases":{},
           "source_sha256":hashlib.sha256((ROOT/"src/adaptive_exposure.py").read_bytes()).hexdigest(),
           "scope":"Four regression geometries, two new heldout geometries and three stop cases; not general surgical autonomy."}
reports = {}
for name,cfg,scenario,parameters,expect_success,reason in cases:
    print("ADAPTIVE CASE "+name,flush=True)
    scene = AdaptiveExposure(cfg,scenario=scenario,**parameters)
    try:
        report = scene.run(True)
        passed = report["success"] == expect_success and report["stop_reason"] == reason
        passed = passed and report["tool_attachment_constraints"] == 0
        if expect_success:
            passed = passed and report["state"] == "COMPLETED" and bool(report["actions"])
            passed = passed and report["min_hold_visible_fraction"] >= cfg.visibility_goal
        else:
            passed = passed and report["state"] == "STOPPED" and report["max_stopped_command_delta"] == 0
            passed = passed and report["stop_tip_drift_mm"] < 0.5
        if name == "outside-domain": passed = passed and report["trajectory_command_steps"] == 0
        report["validation_case"],report["validation_passed"] = name,bool(passed)
        report["validation_group"] = "heldout" if name.startswith("heldout-") else ("regression" if expect_success else "stop-control")
        (out/(name+".json")).write_text(json.dumps(report,indent=2,allow_nan=False),encoding="utf-8")
        reports[name] = report
        summary["cases"][name] = {"passed":bool(passed),"task_success":report["success"],
              "state":report["state"],"stop_reason":report["stop_reason"],"scenario":report["scenario"],
              "action_count":len(report["actions"]),"first_delta_m":report["actions"][0]["delta_m"] if report["actions"] else None,
              "initial_visible_fraction":report["initial_visible_fraction"],"final_visible_fraction":report["final_visible_fraction"],
              "peak_traction_n":report["peak_resultant_contact_force_n"],"peak_axial_strain":report["peak_axial_tensile_strain"],
              "report":name+".json"}
    finally: p.disconnect(scene.client)
    summary["completed"] = len(summary["cases"]) == len(cases)
    if "nominal" in reports and "mirrored-obstacle" in reports:
        a = reports["nominal"]["actions"]; b = reports["mirrored-obstacle"]["actions"]
        summary["opposite_response_to_mirrored_obstacle"] = bool(a and b and a[0]["delta_m"][1]*b[0]["delta_m"][1] < 0)
    summary["all_passed"] = summary["completed"] and all(c["passed"] for c in summary["cases"].values()) and summary.get("opposite_response_to_mirrored_obstacle",False)
    (out/"summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    print(name+": "+("PASS" if passed else "FAIL"),flush=True)
print(json.dumps(summary,indent=2),flush=True)
raise SystemExit(0 if summary["all_passed"] else 1)
