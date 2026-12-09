"""Supported operator GUI: disable Bullet shortcuts so A/P/R/S reach the supervisor."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

import pybullet as p
from adaptive_exposure import AdaptiveExposure,Scenario,ROOT

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--auto-authorize",action="store_true",help="Scripted demonstration, not operator authorization")
    parser.add_argument("--yaw",type=float,default=0)
    parser.add_argument("--protected-side",type=int,choices=[-1,1],default=-1)
    parser.add_argument("--output",type=Path,default=ROOT/"results/appendix-adaptive/manual-gui.json")
    args = parser.parse_args()
    scene = AdaptiveExposure(gui=True,scenario=Scenario(yaw_deg=args.yaw,protected_side=args.protected_side))
    p.configureDebugVisualizer(p.COV_ENABLE_KEYBOARD_SHORTCUTS,0)
    try:
        try: result = scene.run(args.auto_authorize)
        except p.error:
            if p.isConnected(scene.client): raise
            result = {"success":False,"state":"GUI_CLOSED","stop_reason":"window_closed","samples":scene.samples}
        result.update({"interface_source_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                       "keyboard_shortcuts_disabled":True,
                       "interface":"interactive_exposure.py, keys A authorize P pause R resume S stop",
                       "interface_recorded_at_utc":datetime.now(timezone.utc).isoformat()})
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(json.dumps(result,indent=2,allow_nan=False),encoding="utf-8")
        print(json.dumps({k:v for k,v in result.items() if k not in ('samples','actions','roi_points_m')},indent=2),flush=True)
    finally:
        if p.isConnected(scene.client): p.disconnect(scene.client)
    return 0 if result.get("success") or result.get("stop_reason") in ("operator_stop","window_closed") else 1

if __name__ == "__main__": raise SystemExit(main())
