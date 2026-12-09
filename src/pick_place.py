"""CPU pick-and-place benchmark. SI units; physical contact, no object attachment."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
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
DT = 1 / 240


class Scene:
    def __init__(self, gui=False, realtime=False, record=False):
        self.client = p.connect(p.GUI if gui else p.DIRECT)
        if self.client < 0:
            raise RuntimeError("No se pudo abrir PyBullet")
        self.gui, self.realtime, self.record = gui, realtime, record
        self.frames = []
        self.frame_phases = []
        self.step_times = []
        self.phase = ""
        self.steps = 0
        self.max_height = 0.0
        self.lift_contacts = set()
        self.bilateral_lift_steps = 0
        self.unexpected_contacts = 0

    def close(self):
        if p.isConnected(self.client):
            p.disconnect(self.client)

    def setup(self, source, target):
        p.resetSimulation()
        p.setGravity(0, 0, -9.81)
        p.setTimeStep(DT)
        p.setPhysicsEngineParameter(numSolverIterations=100, deterministicOverlappingPairs=1)
        self.target = target
        self.source = source
        self.steps = 0
        self.max_height = 0
        self.lift_contacts = set()
        self.bilateral_lift_steps = 0
        self.unexpected_contacts = 0

        def box(half, pos, color, mass=0):
            collision = p.createCollisionShape(p.GEOM_BOX, halfExtents=half)
            visual = p.createVisualShape(p.GEOM_BOX, halfExtents=half, rgbaColor=color)
            return p.createMultiBody(mass, collision, visual, pos)

        self.table = box([0.38, 0.28, 0.02], [0, 0, -0.02], [0.83, 0.83, 0.79, 1])
        self.pad = box([0.055, 0.055, 0.002], [*target, 0.002], [0.22, 0.59, 0.39, 1])
        self.cube = box([0.018] * 3, [*source, 0.019], [0.94, 0.39, 0.13, 1], 0.025)
        p.changeDynamics(self.cube, -1, lateralFriction=1.0, spinningFriction=0.002,
                         rollingFriction=0.001, restitution=0)
        # Bullet's Windows file loader cannot reliably open absolute UTF-8 paths.
        # A relative ASCII filename works even under a user directory with ñ.
        previous_directory = Path.cwd()
        try:
            os.chdir(ROOT)
            self.robot = p.loadURDF("assets/gripper.urdf", useFixedBase=True)
        finally:
            os.chdir(previous_directory)
        for j in range(p.getNumJoints(self.robot)):
            p.changeDynamics(self.robot, j, lateralFriction=1.3, restitution=0)
        self.pose = [source[0], source[1], 0.24]
        self.grip = 0.0
        for j, value in enumerate(self.pose + [0, 0]):
            p.resetJointState(self.robot, j, value)
        if self.gui:
            p.configureDebugVisualizer(p.COV_ENABLE_GUI, 0)
            p.resetDebugVisualizerCamera(0.82, 45, -35, [0, 0, 0.055])
            p.addUserDebugText("PYBULLET - PICK & PLACE", [-0.31, 0.22, 0.02],
                               textColorRGB=[0.1, 0.2, 0.3], textSize=1.3)
        self.phase = "Preparar"
        self.advance(120)

    def advance(self, count):
        for _ in range(count):
            start = time.perf_counter()
            p.setJointMotorControlArray(self.robot, [0, 1, 2], p.POSITION_CONTROL,
                                        targetPositions=self.pose, forces=[500] * 3,
                                        positionGains=[0.3] * 3, velocityGains=[1] * 3)
            p.setJointMotorControlArray(self.robot, [3, 4], p.POSITION_CONTROL,
                                        targetPositions=[self.grip] * 2, forces=[8] * 2,
                                        positionGains=[0.15] * 2, velocityGains=[1] * 2)
            p.stepSimulation()
            self.step_times.append(time.perf_counter() - start)
            pos, _ = p.getBasePositionAndOrientation(self.cube)
            self.max_height = max(self.max_height, pos[2])
            contacts = p.getContactPoints(self.robot, self.cube)
            if self.phase == "Elevar" and pos[2] > 0.08:
                contact_links = {c[3] for c in contacts if c[9] > 0}
                if {3, 4}.issubset(contact_links):
                    self.lift_contacts.update(contact_links)
                    self.bilateral_lift_steps += 1
            unexpected = any(c[9] > 0.1 for body in (self.table, self.pad)
                             for c in p.getContactPoints(self.robot, body))
            self.unexpected_contacts += int(unexpected)
            self.steps += 1
            if self.record and self.steps % 20 == 0:
                self.capture()
            if self.realtime:
                time.sleep(max(0, DT - (time.perf_counter() - start)))

    def move(self, destination, seconds=0.8):
        origin = self.pose[:]
        count = round(seconds / DT)
        for i in range(1, count + 1):
            t = i / count
            blend = t * t * (3 - 2 * t)
            self.pose = [a + (b - a) * blend for a, b in zip(origin, destination)]
            self.advance(1)
        self.advance(36)

    def capture(self):
        view = p.computeViewMatrixFromYawPitchRoll([0, 0, 0.06], 0.83, 45, -35, 0, 2)
        projection = p.computeProjectionMatrixFOV(48, 640 / 480, 0.01, 3)
        pixels = p.getCameraImage(640, 480, view, projection, renderer=p.ER_TINY_RENDERER)[2]
        raw = pixels.tobytes() if hasattr(pixels, "tobytes") else bytes(pixels)
        frame = Image.frombytes("RGBA", (640, 480), raw).convert("RGB")
        draw = ImageDraw.Draw(frame)
        draw.rectangle((0, 0, 640, 45), fill=(24, 42, 52))
        draw.text((14, 8), "PYBULLET | Pinza virtual | Contacto fisico", fill="white")
        draw.text((14, 25), self.phase, fill=(165, 225, 190))
        self.frames.append(frame)
        self.frame_phases.append(self.phase)

    def trial(self, source, target, no_grip=False):
        self.setup(source, target)
        start = time.perf_counter()
        self.phase = "Descender"
        self.move([*source, 0.082])
        self.phase = "Cerrar pinza"
        self.grip = 0 if no_grip else 0.042
        self.advance(180)
        self.phase = "Elevar"
        self.move([*source, 0.24])
        self.phase = "Transportar"
        self.move([*target, 0.24], 1.2)
        self.phase = "Depositar"
        self.move([*target, 0.087])
        self.phase = "Abrir pinza"
        self.grip = 0
        self.advance(180)
        self.phase = "Retirar"
        self.move([*target, 0.24])
        self.phase = "Comprobar estabilidad"
        self.advance(240)
        final, _ = p.getBasePositionAndOrientation(self.cube)
        velocity, angular = p.getBaseVelocity(self.cube)
        error = math.dist(final[:2], target)
        pad_support = any(c[9] > 0 for c in p.getContactPoints(self.cube, self.pad))
        released = len(p.getContactPoints(self.robot, self.cube)) == 0
        stable = math.dist(velocity, [0, 0, 0]) < 0.01 and math.dist(angular, [0, 0, 0]) < 0.1
        lifted = self.max_height > 0.12 and {3, 4}.issubset(self.lift_contacts)
        success = (lifted and error < 0.015 and abs(final[2] - 0.022) < 0.005
                   and pad_support and released and stable and self.unexpected_contacts == 0)
        return {"success": success, "source_m": source, "target_m": target,
                "final_position_m": list(final), "xy_error_mm": error * 1000,
                "max_object_height_m": self.max_height, "bilateral_contact_during_lift": lifted,
                "simultaneous_bilateral_lift_steps": self.bilateral_lift_steps,
                "supported_by_target": pad_support, "released": released, "stable": stable,
                "unexpected_robot_support_contact_steps": self.unexpected_contacts,
                "steps": self.steps, "simulated_seconds": self.steps * DT,
                "wall_seconds_after_setup": time.perf_counter() - start}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gui", action="store_true")
    parser.add_argument("--realtime", action="store_true")
    parser.add_argument("--trials", type=int, default=1)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--record", type=Path)
    parser.add_argument("--output", type=Path, default=ROOT / "results/latest.json")
    parser.add_argument("--no-grip", action="store_true", help="Negative control: do not close fingers")
    parser.add_argument("--hold", type=float, default=0, help="Keep GUI visible for this many seconds")
    args = parser.parse_args()
    if args.trials < 1 or args.hold < 0 or (args.record and args.trials != 1):
        parser.error("trials >= 1, hold >= 0; recording requires a single trial")
    rng = random.Random(args.seed)
    scene = Scene(args.gui, args.realtime, bool(args.record))
    results = []
    started = time.perf_counter()
    try:
        for i in range(args.trials):
            source = [rng.uniform(-0.2, -0.08), rng.uniform(-0.12, 0.03)]
            target = [rng.uniform(0.08, 0.2), rng.uniform(-0.02, 0.12)]
            result = scene.trial(source, target, args.no_grip)
            results.append(result)
            print(f"Trial {i + 1}/{args.trials}: success={result['success']} error={result['xy_error_mm']:.2f} mm", flush=True)
        times = scene.step_times
        sorted_times = sorted(times)
        elapsed = time.perf_counter() - started
        report = {"schema_version": 1, "measured_at_utc": datetime.now(timezone.utc).isoformat(),
                  "python_version": sys.version.split()[0], "pybullet_version": version("pybullet"),
                  "seed": args.seed, "mode": "GUI" if args.gui else "DIRECT",
                  "negative_control": args.no_grip, "physics_hz": 240,
                  "rendering": "TinyRenderer CPU for recording; OpenGL for GUI",
                  "trials": results, "successes": sum(r["success"] for r in results),
                  "trial_count": len(results), "total_wall_seconds": elapsed,
                  "effective_realtime_factor": sum(r["simulated_seconds"] for r in results) / elapsed,
                  "mean_step_ms": statistics.mean(times) * 1000,
                  "p95_step_ms": sorted_times[int(0.95 * (len(times) - 1))] * 1000,
                  "physics_realtime_factor": DT / statistics.mean(times),
                  "note": "Physics factor excludes image capture, checks and sleep; not display FPS."}
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
        if args.record:
            args.record.parent.mkdir(parents=True, exist_ok=True)
            scene.frames[0].save(args.record, save_all=True, append_images=scene.frames[1:],
                                 duration=83, loop=0)
            preview = Image.new("RGB", (1280, 960), "white")
            phases = ["Cerrar pinza", "Elevar", "Transportar", "Comprobar estabilidad"]
            for i, phase in enumerate(phases):
                index = max(j for j, name in enumerate(scene.frame_phases) if name == phase)
                preview.paste(scene.frames[index], ((i % 2) * 640, (i // 2) * 480))
            preview.save(args.record.with_name(args.record.stem + "-preview.png"))
        print(json.dumps({k: v for k, v in report.items() if k != "trials"}, indent=2), flush=True)
        if args.gui and args.hold:
            time.sleep(args.hold)
    finally:
        scene.close()
    expected = all(not r["success"] for r in results) if args.no_grip else all(r["success"] for r in results)
    return 0 if expected else 1


if __name__ == "__main__":
    raise SystemExit(main())
