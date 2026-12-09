"""Record an actual adaptive-physics run, including a final measured frame."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
import pybullet as p
from adaptive_exposure import AdaptiveExposure,Scenario

parser = argparse.ArgumentParser()
parser.add_argument("--name",default="demo")
parser.add_argument("--mirrored",action="store_true")
parser.add_argument("--stop-at",type=float)
args = parser.parse_args()
if Path(args.name).name != args.name: parser.error("name must be a plain filename stem")
out = ROOT/"results/appendix-adaptive"
out.mkdir(parents=True,exist_ok=True)
scene = AdaptiveExposure(record=True,scenario=Scenario(protected_side=1 if args.mirrored else -1),stop_at=args.stop_at)
try:
    report = scene.run(True)
    scene.capture()
    frames = scene.frames+[scene.frames[-1]]*8
    frames[0].save(out/(args.name+".gif"),save_all=True,append_images=frames[1:],duration=100,loop=0)
    scene.frames[-1].save(out/(args.name+".png"))
    report["rendering"] = "CPU TinyRenderer, including the fixed measurement-camera inset"
    (out/(args.name+".json")).write_text(json.dumps(report,indent=2,allow_nan=False),encoding="utf-8")
    print(json.dumps({"success":report["success"],"state":report["state"],"reason":report["stop_reason"],
                      "visible":report["final_visible_fraction"],"actions":len(report["actions"])},indent=2),flush=True)
finally: p.disconnect(scene.client)
