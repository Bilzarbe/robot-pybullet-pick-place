"""Finite engineering validation of the synthetic exposure and supervisory controls."""
from dataclasses import replace
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
import pybullet as p
from synthetic_appendix import ExposureScene,TissueConfig

out = ROOT/"results/appendix"
out.mkdir(parents=True,exist_ok=True)
base = TissueConfig()
cases = [
    ("nominal",base,{},True,"COMPLETED",None),
    ("compliant-offset",replace(base,spring_n_per_m=1.5,shift_y_m=-0.001),{},True,"COMPLETED",None),
    ("stiffer-offset",replace(base,spring_n_per_m=2.1,shift_y_m=0.001),{},True,"COMPLETED",None),
    ("pause-resume",base,{"pause_at":0.3},True,"COMPLETED",None),
    ("operator-stop",base,{"stop_at":0.3},False,"STOPPED","scripted_operator_stop"),
    ("force-stop",replace(base,force_limit_n=0.005),{},False,"STOPPED","force_limit"),
    ("compression-stop",replace(base,normal_force_limit_n=0.05),{},False,"STOPPED","grip_compression_limit"),
    ("strain-stop",replace(base,strain_limit=0.01),{},False,"STOPPED","strain_limit"),
    ("protected-stop",base,{"toward_protected":True},False,"STOPPED","protected_region"),
    ("no-grip",base,{"no_grip":True},False,"STOPPED","grasp_not_established"),
    ("no-authorization",base,{"authorize":False},False,"WAITING_AUTHORIZATION",None),
]
summary = {"measured_at_utc":datetime.now(timezone.utc).isoformat(),"expected_cases":len(cases),
           "completed":False,"all_passed":False,"cases":{},
           "source_sha256":hashlib.sha256((ROOT/"src/synthetic_appendix.py").read_bytes()).hexdigest(),
           "scope":"Hybrid simulated phantom with solid grip core; no anatomical or clinical validation."}
for name,cfg,parameters,expect_success,expect_state,reason in cases:
    parameters = dict(parameters)
    authorize = parameters.pop("authorize",True)
    print("CASE "+name,flush=True)
    scene = ExposureScene(cfg,**parameters)
    try:
        report = scene.run(authorize)
        passed = report["success"] == expect_success and report["state"] == expect_state and report["stop_reason"] == reason
        passed = passed and report["tool_attachment_constraints"] == 0
        if expect_success:
            passed = passed and report["min_hold_visible_fraction"] >= cfg.visibility_goal
            passed = passed and report["peak_resultant_contact_force_n"] <= cfg.force_limit_n
            passed = passed and report["peak_normal_contact_sum_n"] <= cfg.normal_force_limit_n
            passed = passed and report["peak_axial_tensile_strain"] <= cfg.strain_limit
        if expect_state == "STOPPED":
            scene.supervisor.resume(scene.steps)
            scene.supervisor.authorize("test_attempted_restart",scene.steps)
            passed = passed and scene.supervisor.state == "STOPPED" and report["max_stopped_command_delta"] == 0
            passed = passed and report["stop_tip_drift_mm"] < 0.5
        if name == "pause-resume": passed = passed and report["pause_command_drift"] == 0
        if name == "no-authorization":
            passed = passed and report["trajectory_command_steps"] == 0 and not report["authorization"]
        if name == "force-stop": passed = passed and report["peak_resultant_contact_force_n"] > cfg.force_limit_n
        if name == "compression-stop": passed = passed and report["peak_normal_contact_sum_n"] > cfg.normal_force_limit_n
        if name == "strain-stop": passed = passed and report["peak_axial_tensile_strain"] > cfg.strain_limit
        report["validation_case"] = name
        report["validation_passed"] = bool(passed)
        (out/(name+".json")).write_text(json.dumps(report,indent=2,allow_nan=False),encoding="utf-8")
        summary["cases"][name] = {"passed":bool(passed),"task_success":report["success"],"state":report["state"],
                    "reason":report["stop_reason"],"initial_visible_fraction":report["initial_visible_fraction"],
                    "final_visible_fraction":report["final_visible_fraction"],
                    "peak_traction_n":report["peak_resultant_contact_force_n"],
                    "peak_normal_sum_n":report["peak_normal_contact_sum_n"],
                    "peak_axial_tensile_strain":report["peak_axial_tensile_strain"],
                    "stop_tip_drift_mm":report["stop_tip_drift_mm"],"report":name+".json"}
    finally: p.disconnect(scene.client)
    summary["completed"] = len(summary["cases"]) == len(cases)
    summary["all_passed"] = summary["completed"] and all(c["passed"] for c in summary["cases"].values())
    (out/"summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    print(name+": "+("PASS" if passed else "FAIL"),flush=True)
print(json.dumps(summary,indent=2),flush=True)
raise SystemExit(0 if summary["all_passed"] else 1)
