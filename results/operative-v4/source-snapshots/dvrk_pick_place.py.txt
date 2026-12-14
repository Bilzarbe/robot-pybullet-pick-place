"""Physical pick and place using the open SurRoL dVRK PSM model (native scale)."""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
import math
import os
from pathlib import Path
import random
import statistics
import sys
import time

import pybullet as p
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
DT = 1 / 480
COMMIT = "a903fa6de40b41e1cad12ddd2d4a6758ec78e817"


@dataclass(frozen=True)
class Conditions:
    mass_g: float = 1.0
    lateral_friction: float = 1.2
    angular_friction: float = 0.0002
    jaw_torque_nm: float = 0.001
    initial_yaw_rad: float = 0.0


class DvrkScene:
    def __init__(self, gui=False, realtime=False, record=False):
        self.client = p.connect(p.GUI if gui else p.DIRECT)
        if self.client < 0:
            raise RuntimeError("No se pudo abrir PyBullet")
        self.gui, self.realtime, self.record = gui, realtime, record
        self.frames, self.frame_phases, self.step_times = [], [], []

    def close(self):
        if p.isConnected(self.client):
            p.disconnect(self.client)

    @staticmethod
    def box(half, pos, color, mass=0, orientation=(0, 0, 0, 1)):
        collision = p.createCollisionShape(p.GEOM_BOX, halfExtents=half)
        visual = p.createVisualShape(p.GEOM_BOX, halfExtents=half, rgbaColor=color)
        return p.createMultiBody(mass, collision, visual, pos, orientation)

    def setup(self, source, target, conditions=None):
        self.conditions = conditions or Conditions()
        cfg = self.conditions
        p.resetSimulation()
        p.setGravity(0, 0, -9.81)
        p.setTimeStep(DT)
        p.setPhysicsEngineParameter(numSolverIterations=150, deterministicOverlappingPairs=1,
                                    contactBreakingThreshold=0.0005)
        self.source, self.target = source, target
        self.steps, self.max_height, self.bilateral_steps, self.unexpected_contacts = 0, 0, 0, 0
        self.max_ik_error = 0
        self.table = self.box([0.085, 0.065, 0.01], [0, 0, -0.01], [0.83, 0.83, 0.79, 1])
        self.pad = self.box([0.009, 0.009, 0.001], [*target, 0.001], [0.2, 0.6, 0.4, 1])
        self.cube = self.box([0.002] * 3, [*source, 0.0021], [0.95, 0.4, 0.12, 1],
                             cfg.mass_g / 1000, p.getQuaternionFromEuler([0, 0, cfg.initial_yaw_rad]))
        # A finite fingertip contact patch resists rolling/twisting. The old
        # point-contact approximation allowed the cube to pivot during transit.
        p.changeDynamics(self.cube, -1, lateralFriction=cfg.lateral_friction,
                         spinningFriction=cfg.angular_friction, rollingFriction=cfg.angular_friction,
                         restitution=0, contactProcessingThreshold=0)
        previous = Path.cwd()
        try:
            os.chdir(ROOT)
            self.robot = p.loadURDF("assets/dvrk_psm/psm.urdf", basePosition=[0, -0.4864, 0.22],
                                    useFixedBase=True, flags=p.URDF_MAINTAIN_LINK_ORDER)
        finally:
            os.chdir(previous)
        self.joints = [i for i in range(p.getNumJoints(self.robot)) if p.getJointInfo(self.robot, i)[2] != p.JOINT_FIXED]
        self.joint_names = [p.getJointInfo(self.robot, i)[1].decode() for i in range(p.getNumJoints(self.robot))]
        for i in range(p.getNumJoints(self.robot)):
            p.changeDynamics(self.robot, i, lateralFriction=cfg.lateral_friction, restitution=0)
        for i in (6, 7):
            p.changeDynamics(self.robot, i, spinningFriction=cfg.angular_friction,
                             rollingFriction=cfg.angular_friction)
        self.arm = [0, 0, 0.175, 0, 0, 0]
        self.jaw = math.radians(65) / 2
        for joint, value in zip(self.joints, self.joint_targets()):
            p.resetJointState(self.robot, joint, value)
        self.orientation = p.getLinkState(self.robot, 8, computeForwardKinematics=True)[5]
        self.arm = self.solve([*source, 0.04])
        for joint, value in zip(self.joints, self.joint_targets()):
            p.resetJointState(self.robot, joint, value)
        self.rcm_initial = p.getLinkState(self.robot, 13, computeForwardKinematics=True)[4]
        if self.gui:
            p.configureDebugVisualizer(p.COV_ENABLE_GUI, 0)
            p.resetDebugVisualizerCamera(0.16, 50, -32, [0, 0, 0.025])
        self.phase = "Preparar"
        self.advance(240)

    def joint_targets(self):
        values = {i: q for i, q in enumerate(self.arm)}
        values.update({6: -self.jaw, 7: self.jaw, 9: self.arm[1], 10: -self.arm[1],
                       11: -self.arm[1], 12: self.arm[1]})
        return [values[i] for i in self.joints]

    def solve(self, point):
        result = p.calculateInverseKinematics(self.robot, 8, point, self.orientation,
                                             jointDamping=[0.0001] * len(self.joints),
                                             maxNumIterations=300, residualThreshold=1e-8)
        arm = list(result[:6])
        for i, value in enumerate(arm):
            info = p.getJointInfo(self.robot, i)
            if not info[8] - 1e-5 <= value <= info[9] + 1e-5:
                raise ValueError(f"IK outside joint limit: {self.joint_names[i]} = {value}")
        return arm

    def advance(self, count):
        for _ in range(count):
            start = time.perf_counter()
            forces = [100, 100, 100, 2, 2, 2, self.conditions.jaw_torque_nm,
                      self.conditions.jaw_torque_nm, 100, 100, 100, 100]
            p.setJointMotorControlArray(self.robot, self.joints, p.POSITION_CONTROL,
                                        targetPositions=self.joint_targets(), forces=forces,
                                        positionGains=[0.2] * len(self.joints),
                                        velocityGains=[1] * len(self.joints))
            p.stepSimulation()
            self.step_times.append(time.perf_counter() - start)
            pos, _ = p.getBasePositionAndOrientation(self.cube)
            self.max_height = max(self.max_height, pos[2])
            contacts = {c[3] for c in p.getContactPoints(self.robot, self.cube) if c[9] > 0}
            if self.phase == "Elevar" and pos[2] > 0.015 and {6, 7}.issubset(contacts):
                self.bilateral_steps += 1
            self.unexpected_contacts += int(any(c[9] > 0.01 for body in (self.table, self.pad)
                                                for c in p.getContactPoints(self.robot, body)))
            self.steps += 1
            if self.record and self.steps % 40 == 0:
                self.capture()
            if self.realtime:
                time.sleep(max(0, DT - (time.perf_counter() - start)))

    def move(self, point, seconds=0.9):
        origin = self.arm[:]
        destination = self.solve(point)
        count = round(seconds / DT)
        for i in range(1, count + 1):
            t = i / count
            blend = t * t * (3 - 2 * t)
            self.arm = [a + (b - a) * blend for a, b in zip(origin, destination)]
            self.advance(1)
        self.advance(120)
        actual = p.getLinkState(self.robot, 8, computeForwardKinematics=True)[4]
        self.max_ik_error = max(self.max_ik_error, math.dist(point, actual))

    def image(self, overview=False):
        focus, distance = ([0, -0.20, 0.35], 1.65) if overview else ([0, 0, 0.025], 0.16)
        view = p.computeViewMatrixFromYawPitchRoll(focus, distance, 50, -32, 0, 2)
        projection = p.computeProjectionMatrixFOV(45, 640 / 480, 0.0005, 3)
        pixels = p.getCameraImage(640, 480, view, projection, renderer=p.ER_TINY_RENDERER)[2]
        raw = pixels.tobytes() if hasattr(pixels, "tobytes") else bytes(pixels)
        frame = Image.frombytes("RGBA", (640, 480), raw).convert("RGB")
        draw = ImageDraw.Draw(frame)
        draw.rectangle((0, 0, 640, 45), fill=(24, 42, 52))
        draw.text((14, 8), "da Vinci Research Kit | PSM de SurRoL | Escala 1:1", fill="white")
        draw.text((14, 25), self.phase + " | Objeto de 4 mm", fill=(165, 225, 190))
        return frame

    def capture(self):
        self.frames.append(self.image())
        self.frame_phases.append(self.phase)

    def trial(self, source, target, no_grip=False, conditions=None):
        self.setup(source, target, conditions)
        start = time.perf_counter()
        self.phase = "Descender"
        self.move([*source, 0.0008])
        self.phase = "Cerrar pinza"
        initial_jaw = self.jaw
        desired_jaw = math.radians(65) / 2 if no_grip else 0
        for i in range(1, 241):
            self.jaw = initial_jaw + (desired_jaw - initial_jaw) * i / 240
            self.advance(1)
        self.advance(120)
        self.phase = "Elevar"
        self.move([*source, 0.04], 1.1)
        # Object state is an explicit simulator sensor, not camera perception.
        # Account for the measured offset between the actual grasp and tool tip.
        cube_pose = p.getBasePositionAndOrientation(self.cube)[0]
        tip_pose = p.getLinkState(self.robot, 8, computeForwardKinematics=True)[4]
        offset = [a - b for a, b in zip(cube_pose, tip_pose)]
        self.phase = "Transportar"
        self.move([target[0] - offset[0], target[1] - offset[1], 0.04], 1.3)
        cube_pose, cube_orientation = p.getBasePositionAndOrientation(self.cube)
        transport_tilt = math.degrees(math.acos(min(1, abs(p.getMatrixFromQuaternion(cube_orientation)[8]))))
        tip_pose = p.getLinkState(self.robot, 8, computeForwardKinematics=True)[4]
        offset = [a - b for a, b in zip(cube_pose, tip_pose)]
        # A grasped cube may be rotated. Use its actual bottom, not an assumed
        # axis-aligned half-height, to avoid driving it into the target pad.
        cube_bottom = p.getAABB(self.cube)[0][2]
        pad_top = p.getAABB(self.pad)[1][2]
        release_tip_z = tip_pose[2] + pad_top - cube_bottom + 0.0001
        self.phase = "Depositar"
        self.move([target[0] - offset[0], target[1] - offset[1], release_tip_z], 1.1)
        before_release, release_orientation = p.getBasePositionAndOrientation(self.cube)
        release_tilt = math.degrees(math.acos(min(1, abs(p.getMatrixFromQuaternion(release_orientation)[8]))))
        self.phase = "Abrir pinza"
        initial_jaw = self.jaw
        for i in range(1, 241):
            self.jaw = initial_jaw + (math.radians(65) / 2 - initial_jaw) * i / 240
            self.advance(1)
        self.advance(240)
        self.phase = "Retirar"
        self.move([*target, 0.04])
        self.phase = "Comprobar estabilidad"
        self.advance(480)
        final, _ = p.getBasePositionAndOrientation(self.cube)
        linear, angular = p.getBaseVelocity(self.cube)
        error = math.dist(final[:2], target)
        pad_support = any(c[9] > 0 for c in p.getContactPoints(self.cube, self.pad))
        released = len(p.getContactPoints(self.robot, self.cube)) == 0
        stable = math.dist(linear, [0, 0, 0]) < 0.002 and math.dist(angular, [0, 0, 0]) < 0.1
        lifted = self.bilateral_steps > 0 and self.max_height > 0.025
        cube_bounds, pad_bounds = p.getAABB(self.cube), p.getAABB(self.pad)
        inside_target = all(cube_bounds[0][i] >= pad_bounds[0][i] and
                            cube_bounds[1][i] <= pad_bounds[1][i] for i in (0, 1))
        rcm = p.getLinkState(self.robot, 13, computeForwardKinematics=True)[4]
        # Basic task: the complete object is stably inside the target pad.
        # Keep the more demanding 2 mm precision goal as a separate outcome.
        success = (lifted and inside_target and error < 0.006 and abs(final[2] - 0.004) < 0.0008
                   and pad_support and released and stable and self.unexpected_contacts == 0)
        return {"success": success, "source_m": source, "target_m": target,
                "conditions": asdict(self.conditions),
                "precision_2mm": success and error < 0.002, "fully_inside_target": inside_target,
                "final_position_m": list(final), "xy_error_mm": error * 1000,
                "xy_error_before_release_mm": math.dist(before_release[:2], target) * 1000,
                "object_tilt_after_transport_deg": transport_tilt,
                "object_tilt_before_release_deg": release_tilt,
                "release_xy_displacement_mm": math.dist(before_release[:2], final[:2]) * 1000,
                "max_object_height_m": self.max_height, "simultaneous_bilateral_lift_steps": self.bilateral_steps,
                "supported_by_target": pad_support, "released": released, "stable": stable,
                "unexpected_robot_support_contact_steps": self.unexpected_contacts,
                "max_endpoint_tracking_error_mm": self.max_ik_error * 1000,
                "rcm_drift_mm": math.dist(rcm, self.rcm_initial) * 1000,
                "steps": self.steps, "simulated_seconds": self.steps * DT,
                "wall_seconds_after_setup": time.perf_counter() - start}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gui", action="store_true")
    parser.add_argument("--realtime", action="store_true")
    parser.add_argument("--trials", type=int, default=1)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--record", type=Path)
    parser.add_argument("--overview", type=Path)
    parser.add_argument("--output", type=Path, default=ROOT / "results/dvrk-latest.json")
    parser.add_argument("--no-grip", action="store_true")
    parser.add_argument("--randomize", action="store_true", help="Vary mass, yaw, friction and jaw torque reproducibly")
    parser.add_argument("--require-precision", action="store_true", help="Fail unless every positive trial is within 2 mm")
    parser.add_argument("--hold", type=float, default=0)
    args = parser.parse_args()
    if args.trials < 1 or args.hold < 0 or (args.record and args.trials != 1):
        parser.error("trials >= 1, hold >= 0; recording requires one trial")
    rng = random.Random(args.seed)
    conditions_rng = random.Random(args.seed + 65537)
    scene = DvrkScene(args.gui, args.realtime, bool(args.record))
    results = []
    started = time.perf_counter()
    try:
        for i in range(args.trials):
            source = [rng.uniform(-0.02, -0.01), rng.uniform(-0.012, 0.008)]
            target = [rng.uniform(0.01, 0.02), rng.uniform(-0.008, 0.012)]
            conditions = Conditions()
            if args.randomize:
                conditions = Conditions(mass_g=conditions_rng.uniform(0.8, 1.2),
                                        lateral_friction=conditions_rng.uniform(0.9, 1.5),
                                        angular_friction=conditions_rng.uniform(0.0001, 0.0003),
                                        jaw_torque_nm=conditions_rng.uniform(0.0008, 0.0012),
                                        initial_yaw_rad=conditions_rng.uniform(-math.pi / 9, math.pi / 9))
            result = scene.trial(source, target, args.no_grip, conditions)
            results.append(result)
            print(f"dVRK {i + 1}/{args.trials}: success={result['success']} precision={result['precision_2mm']} error={result['xy_error_mm']:.3f} mm tilt={result['object_tilt_after_transport_deg']:.2f} deg", flush=True)
        elapsed = time.perf_counter() - started
        times = scene.step_times
        errors = [r["xy_error_mm"] for r in results]
        report = {"schema_version": 2, "model": "SurRoL dVRK PSM", "model_commit": COMMIT,
                  "controller_source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  "model_scale": 1, "object_size_mm": 4,
                  "object_mass_g": None if args.randomize else 1,
                  "measured_at_utc": datetime.now(timezone.utc).isoformat(),
                  "python_version": sys.version.split()[0], "pybullet_version": version("pybullet"),
                  "mode": "GUI" if args.gui else "DIRECT", "negative_control": args.no_grip,
                  "randomized_conditions": args.randomize, "require_precision": args.require_precision,
                  "physics_hz": 1 / DT, "seed": args.seed, "trials": results,
                  "successes": sum(r["success"] for r in results), "trial_count": len(results),
                  "precision_successes_2mm": sum(r["precision_2mm"] for r in results),
                  "mean_xy_error_mm": statistics.mean(errors), "max_xy_error_mm": max(errors),
                  "p95_xy_error_mm": sorted(errors)[math.ceil(0.95 * len(errors)) - 1],
                  "task_center_tolerance_mm": 6, "precision_center_tolerance_mm": 2,
                  "total_wall_seconds": elapsed,
                  "effective_realtime_factor": sum(r["simulated_seconds"] for r in results) / elapsed,
                  "mean_step_ms": statistics.mean(times) * 1000,
                  "p95_step_ms": sorted(times)[int(0.95 * (len(times) - 1))] * 1000,
                  "physics_realtime_factor": DT / statistics.mean(times),
                  "note": "Approximate simulation dynamics; no attachment constraints. Physics factor is not display FPS."}
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
        if args.record:
            args.record.parent.mkdir(parents=True, exist_ok=True)
            scene.frames[0].save(args.record, save_all=True, append_images=scene.frames[1:], duration=83, loop=0)
            preview = Image.new("RGB", (1280, 960), "white")
            for i, phase in enumerate(["Cerrar pinza", "Elevar", "Transportar", "Comprobar estabilidad"]):
                index = max(j for j, name in enumerate(scene.frame_phases) if name == phase)
                preview.paste(scene.frames[index], ((i % 2) * 640, (i // 2) * 480))
            preview.save(args.record.with_name(args.record.stem + "-preview.png"))
        if args.overview:
            args.overview.parent.mkdir(parents=True, exist_ok=True)
            scene.image(overview=True).save(args.overview)
        print(json.dumps({k: v for k, v in report.items() if k != "trials"}, indent=2), flush=True)
        if args.gui and args.hold:
            time.sleep(args.hold)
    finally:
        scene.close()
    expected = (all(not r["success"] for r in results) if args.no_grip else
                all(r["precision_2mm"] if args.require_precision else r["success"] for r in results))
    return 0 if expected else 1


if __name__ == "__main__":
    raise SystemExit(main())
