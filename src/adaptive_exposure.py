"""Feedback-driven synthetic exposure across geometric scenarios, using simulator state."""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import time

import numpy as np
import pybullet as p

from synthetic_appendix import DT, ROOT, ExposureScene, TissueConfig, norm, sub


@dataclass(frozen=True)
class Scenario:
    yaw_deg: float = 0
    translate_x_m: float = 0
    translate_y_m: float = 0
    target_along_m: float = 0
    target_across_m: float = 0
    protected_side: int = -1
    camera_offset_x_m: float = 0
    camera_offset_y_m: float = 0


class AdaptiveExposure(ExposureScene):
    def __init__(self, *args, scenario=Scenario(), **kwargs):
        super().__init__(*args,**kwargs)
        self.scenario = scenario
        self.actions = []

    def setup(self):
        recording = self.record
        self.record = False
        super().setup()
        s = self.scenario
        theta = math.radians(s.yaw_deg)
        rotation = np.array([[math.cos(theta),-math.sin(theta),0],
                             [math.sin(theta),math.cos(theta),0],[0,0,1]])
        shift = np.array([s.translate_x_m,s.translate_y_m,0])
        def point(x): return (rotation@np.array(x)+shift).tolist()
        def rotate_body(body, local_position=None):
            pos,orn = p.getBasePositionAndOrientation(body)
            linear,angular = p.getBaseVelocity(body)
            new_orn = p.multiplyTransforms([0,0,0],p.getQuaternionFromEuler([0,0,theta]),[0,0,0],orn)[1]
            p.resetBasePositionAndOrientation(body,point(pos if local_position is None else local_position),new_orn)
            p.resetBaseVelocity(body,(rotation@np.array(linear)).tolist(),(rotation@np.array(angular)).tolist())
        # All resets are initialization, before authorization; no tissue pose is
        # overwritten by the policy while physics is running.
        for body in self.nodes: rotate_body(body)
        rotate_body(self.grip_core)
        rotate_body(self.cecum)
        local_roi = [s.target_along_m,self.cfg.shift_y_m+s.target_across_m,0.0003]
        rotate_body(self.roi,local_roi)
        protected = [0.015,self.cfg.shift_y_m+s.protected_side*0.015,0.006]
        rotate_body(self.protected,protected)
        self.protected_center = point(protected)
        self.roi_center = point(local_roi)
        self.roi_points = [point([local_roi[0]+(i-2)*0.0008,local_roi[1]+(j-2)*0.0006,0.00046])
                           for i in range(5) for j in range(5)]
        self.eye = [self.roi_center[0]+s.camera_offset_x_m,
                    self.roi_center[1]+s.camera_offset_y_m,0.15]
        self.initial = [tuple(point(x)) for x in self.initial]
        self.reference_positions = [tuple(point(x)) for x in self.reference_positions]
        self.positions = [p.getBasePositionAndOrientation(b)[0] for b in self.nodes]
        # Match the jaw orientation to the observed gripping core rather than
        # approaching every rotated specimen with the nominal wrist pose.
        self.orientation = p.multiplyTransforms([0,0,0],p.getQuaternionFromEuler([0,0,theta]),
                                                [0,0,0],self.orientation)[1]
        for body in self.nodes:
            p.changeVisualShape(body,-1,rgbaColor=[0.9,0.48,0.52,0])
        self.initial_visibility = self.visibility()
        self.update_visual()
        self.record = recording
        if self.record: self.capture()
        if (abs(s.yaw_deg) > 40 or max(abs(s.translate_x_m),abs(s.translate_y_m)) > 0.006
                or abs(s.target_along_m) > 0.006 or abs(s.target_across_m) > 0.0015
                or max(abs(s.camera_offset_x_m),abs(s.camera_offset_y_m)) > 0.02):
            self.stop("outside_synthetic_domain")

    def predicted_visibility(self, positions):
        previous = self.positions
        try:
            self.positions = positions
            return self.visibility()
        finally: self.positions = previous

    def choose_action(self):
        """Replan from current tissue geometry, target, limits and obstacle.

        A linear displacement field is only a short-horizon prediction. Each
        real motion is executed through contact physics, then measured again.
        """
        xyz = np.array(self.positions)
        centers = xyz.reshape(self.cfg.rings,self.cfg.sectors,3).mean(axis=1)
        roi = np.array(self.roi_center)
        nearest = int(np.argmin(np.linalg.norm(centers[:,:2]-roi[:2],axis=1)))
        lo,hi = max(0,nearest-1),min(self.cfg.rings-1,nearest+1)
        tangent = centers[hi]-centers[lo]
        tangent[2] = 0
        if np.linalg.norm(tangent) < 1e-8: return None
        tangent /= np.linalg.norm(tangent)
        normal = np.array([-tangent[1],tangent[0],0.])
        influence = np.repeat(np.linspace(0,1,self.cfg.rings),self.cfg.sectors)[:,None]
        tip = np.array(self.tip())
        lower,upper = map(np.array,p.getAABB(self.protected))
        candidates = []
        for direction in (normal,-normal):
            look = direction*0.010 + np.array([0,0,0.006])
            predicted = xyz+influence*look
            strain = max(0.,max(np.linalg.norm(predicted[a]-predicted[b])/rest-1
                                for (a,b),rest in self.reference_lengths.items()))
            # Conservative instrument-path test against the protected AABB.
            path = [tip+t*look for t in np.linspace(0,1,11)]
            collision = any(np.all(x >= lower-0.003) and np.all(x <= upper+0.003) for x in path)
            if collision or strain > self.cfg.strain_limit: continue
            visible = self.predicted_visibility(predicted.tolist())
            endpoint = tip+look
            clearance = np.linalg.norm(np.maximum(lower-endpoint,np.maximum(endpoint-upper,0)))
            score = 100*visible-2*strain+clearance
            candidates.append((score,direction,visible,strain))
        if not candidates: return None
        _,direction,visible,strain = max(candidates,key=lambda x:x[0])
        return {"delta_m":(direction*0.002+np.array([0,0,0.0015])).tolist(),
                "predicted_visible_fraction":visible,"predicted_axial_strain":strain}

    def move(self, point, seconds):
        if self.phase != "Traccionar":
            try: return super().move(point,seconds)
            except ValueError:
                self.stop("kinematic_workspace_limit"); return
        # No fixed destination: terminate when observed visibility is sufficient.
        for _ in range(12):
            if self.supervisor.state != "RUNNING": return
            observed = self.visibility()
            if observed >= min(1.0,self.cfg.visibility_goal+0.16):
                # A transient view during deformation is not stable exposure.
                super().advance(200)
                recent = [s["visible_fraction"] for s in self.samples[-4:]]
                if self.supervisor.state != "RUNNING": return
                if len(recent) == 4 and min(recent) >= self.cfg.visibility_goal: return
            action = self.choose_action()
            if action is None:
                self.stop("no_feasible_exposure_action"); return
            start_tip = np.array(self.tip())
            goal = (start_tip+np.array(action["delta_m"])).tolist()
            action.update({"step":self.steps,"visible_before":observed,"start_tip_m":start_tip.tolist(),"goal_tip_m":goal})
            self.actions.append(action)
            try: super().move(goal,0.24)
            except ValueError:
                self.stop("kinematic_workspace_limit"); return
            if self.supervisor.state == "RUNNING": super().advance(120)
            action["visible_after"] = self.visibility()
            action["traction_after_n"] = self.force
            action["strain_after"] = self.strain
            if self.stop_pose is not None: return
        if self.visibility() < self.cfg.visibility_goal: self.stop("exposure_action_budget")

    def run(self,auto_authorize=False):
        result = super().run(auto_authorize)
        result.update({"controller":"receding-horizon geometric exposure using simulator-state feedback",
                       "adaptive_source_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                       "scenario":asdict(self.scenario),"actions":self.actions,
                       "fixed_retraction_destination":False,
                       "policy_note":"Uses simulated geometry and forces, not camera anatomy recognition or a trained surgical policy."})
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gui",action="store_true")
    parser.add_argument("--auto-authorize",action="store_true")
    parser.add_argument("--yaw",type=float,default=0)
    parser.add_argument("--target-across",type=float,default=0)
    parser.add_argument("--target-along",type=float,default=0)
    parser.add_argument("--protected-side",type=int,choices=[-1,1],default=-1)
    parser.add_argument("--no-grip",action="store_true")
    parser.add_argument("--stop-at",type=float)
    parser.add_argument("--record",type=Path)
    parser.add_argument("--output",type=Path,default=ROOT/"results/appendix-adaptive/latest.json")
    args = parser.parse_args()
    scenario = Scenario(yaw_deg=args.yaw,target_across_m=args.target_across,
                        target_along_m=args.target_along,protected_side=args.protected_side)
    scene = AdaptiveExposure(gui=args.gui,record=bool(args.record),scenario=scenario,
                             no_grip=args.no_grip,stop_at=args.stop_at)
    try:
        try:
            result = scene.run(args.auto_authorize)
        except p.error:
            if not args.gui or p.isConnected(scene.client): raise
            result = {"success":False,"state":"GUI_CLOSED","stop_reason":"window_closed",
                      "mode":"GUI","samples":scene.samples,
                      "note":"Closing the window ends the simulation. Use S for a latched supervised stop."}
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(json.dumps(result,indent=2,allow_nan=False),encoding="utf-8")
        if args.record and scene.frames:
            args.record.parent.mkdir(parents=True,exist_ok=True)
            scene.frames[0].save(args.record,save_all=True,append_images=scene.frames[1:],duration=100,loop=0)
            scene.frames[-1].save(args.record.with_suffix(".png"))
        print(json.dumps({k:v for k,v in result.items() if k not in ("samples","roi_points_m","actions")},indent=2),flush=True)
    finally:
        if p.isConnected(scene.client): p.disconnect(scene.client)
    return 0 if result["success"] else 1


if __name__ == "__main__": raise SystemExit(main())
