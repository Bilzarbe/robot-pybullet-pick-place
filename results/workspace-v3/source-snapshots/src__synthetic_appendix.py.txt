"""Instrumented synthetic appendix exposure. Discrete mass-spring surface, not clinical tissue."""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import random
import time

import pybullet as p
import numpy as np
from PIL import Image, ImageDraw

from dvrk_pick_place import DvrkScene, ROOT

DT = 1 / 1000


def add(a, b): return tuple(x + y for x, y in zip(a, b))
def sub(a, b): return tuple(x - y for x, y in zip(a, b))
def mul(a, k): return tuple(x * k for x in a)
def dot(a, b): return sum(x * y for x, y in zip(a, b))
def cross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def norm(a): return math.sqrt(dot(a, a))


@dataclass(frozen=True)
class TissueConfig:
    rings: int = 11
    sectors: int = 8
    length_m: float = 0.030
    radius_m: float = 0.0025
    particle_radius_m: float = 0.0010
    mass_kg: float = 0.001
    spring_n_per_m: float = 1.8
    damping_ns_per_m: float = 0.0015
    force_limit_n: float = 0.25
    normal_force_limit_n: float = 0.8
    strain_limit: float = 0.65
    visibility_goal: float = 0.80
    shift_y_m: float = 0.0


class Supervisor:
    """Latched stop; pause holds commands while physics continues. No automatic restart."""
    def __init__(self):
        self.state = "WAITING_AUTHORIZATION"
        self.reason = None
        self.events = []

    def transition(self, state, reason, step):
        if self.state == "STOPPED":
            return
        self.state = state
        self.events.append({"step": step, "time_s": step * DT, "state": state, "reason": reason})

    def authorize(self, source, step):
        if self.state == "WAITING_AUTHORIZATION": self.transition("RUNNING", source, step)

    def pause(self, step):
        if self.state == "RUNNING": self.transition("PAUSED", "operator_pause", step)

    def resume(self, step):
        if self.state == "PAUSED": self.transition("RUNNING", "operator_resume", step)

    def stop(self, reason, step):
        if self.state != "STOPPED":
            self.reason = reason
            self.transition("STOPPED", reason, step)


class ExposureScene:
    def __init__(self, cfg=TissueConfig(), gui=False, realtime=False, record=False,
                 stop_at=None, pause_at=None, no_grip=False, toward_protected=False):
        self.cfg, self.gui, self.realtime, self.record = cfg, gui, realtime, record
        self.stop_at, self.pause_at, self.no_grip = stop_at, pause_at, no_grip
        self.toward_protected = toward_protected
        self.client = p.connect(p.GUI if gui else p.DIRECT)
        if self.client < 0: raise RuntimeError("Cannot connect to PyBullet")
        self.supervisor = Supervisor()
        self.frames, self.samples = [], []
        self.steps, self.motion_steps, self.grasp_contact_steps = 0, 0, 0
        self.phase = "Preparar"
        self.peak_force, self.peak_normal, self.peak_strain = 0, 0, 0
        self.command_start = None
        self.stop_pose = None
        self.max_stop_drift = 0
        self.ever_grasped = False
        self.visual_body = None
        self.pause_test_done = False
        self.trajectory_command_steps = 0
        self.max_stopped_command_delta = 0

    def setup(self):
        c = self.cfg
        p.resetSimulation()
        p.setGravity(0, 0, -9.81)
        p.setTimeStep(DT)
        p.setPhysicsEngineParameter(numSolverIterations=80, deterministicOverlappingPairs=1)
        self.floor = DvrkScene.box([0.060, 0.045, 0.008], [0, 0, -0.008], [0.83, 0.76, 0.71, 1])
        self.cecum = p.createMultiBody(0, -1, p.createVisualShape(p.GEOM_SPHERE,
                              radius=0.013, rgbaColor=[0.78, 0.42, 0.44, 1]), [-0.030, c.shift_y_m, 0.0045])
        self.roi_center = [0.0, c.shift_y_m, 0.0003]
        self.roi = DvrkScene.box([0.002, 0.0015, 0.00015], self.roi_center, [0.13, 0.7, 0.37, 1])
        self.roi_points = [[self.roi_center[0] + (i-2)*0.0008,
                            self.roi_center[1] + (j-2)*0.0006, 0.00046] for i in range(5) for j in range(5)]
        self.eye = [0.0, c.shift_y_m, 0.15]
        self.protected_center = [0.015, c.shift_y_m - 0.015, 0.006]
        self.protected = DvrkScene.box([0.006, 0.003, 0.006], self.protected_center, [0.65, 0.2, 0.22, 0.65])
        collision = p.createCollisionShape(p.GEOM_SPHERE, radius=c.particle_radius_m)
        self.nodes, self.initial = [], []
        for r in range(c.rings):
            for s in range(c.sectors):
                angle = 2 * math.pi * s / c.sectors
                point = [-0.018 + r*c.length_m/(c.rings-1),
                         c.shift_y_m + c.radius_m*math.cos(angle), 0.004 + c.radius_m*math.sin(angle)]
                body = p.createMultiBody(0 if r == 0 else c.mass_kg/((c.rings-1)*c.sectors), collision, -1, point)
                p.changeDynamics(body, -1, lateralFriction=1.2, rollingFriction=0.0001,
                                 spinningFriction=0.0001, restitution=0, linearDamping=0.03, angularDamping=0.03)
                self.nodes.append(body)
                self.initial.append(tuple(point))
        self.node_set = set(self.nodes)
        # Hybrid phantom: a solid distal gripping core transfers traction to
        # the deformable surface through bilateral springs. It is never tied
        # to the robot. This is a declared grip surrogate, not soft jaw contact.
        self.grip_core = DvrkScene.box([0.002]*3,[0.012,c.shift_y_m,0.004],[0.83,0.35,0.4,1],0.0002)
        p.changeDynamics(self.grip_core,-1,lateralFriction=1.2,rollingFriction=0.0002,
                         spinningFriction=0.0002,restitution=0)
        for body in self.nodes: p.setCollisionFilterPair(self.grip_core,body,-1,-1,0)
        self.grip_offsets = [sub(point,[0.012,c.shift_y_m,0.004]) for point in self.initial[-c.sectors:]]
        # Neighboring samples are coupled by springs, not mutual hard collision.
        for i, a in enumerate(self.nodes):
            for b in self.nodes[i+1:]: p.setCollisionFilterPair(a, b, -1, -1, 0)
        edge_map = {}
        def edge(a, b, scale, axial=False):
            key = tuple(sorted((a, b)))
            edge_map[key] = (key[0], key[1], norm(sub(self.initial[a], self.initial[b])), scale, axial)
        self.faces = []
        n = c.sectors
        for r in range(c.rings):
            for s in range(n):
                a, b = r*n+s, r*n+(s+1)%n
                edge(a, b, 1)
                edge(a, r*n+(s+n//2)%n, 0.6)
                if r < c.rings-1:
                    d, e = (r+1)*n+s, (r+1)*n+(s+1)%n
                    edge(a, d, 1, True)
                    edge(a, e, 0.5)
                    edge(b, d, 0.5)
                    self.faces.extend([(a, b, d), (b, e, d)])
                if r < c.rings-2: edge(a, (r+2)*n+s, 0.3)
        self.edges = list(edge_map.values())
        self.edge_a = np.array([e[0] for e in self.edges],dtype=int)
        self.edge_b = np.array([e[1] for e in self.edges],dtype=int)
        self.rest_lengths = np.array([e[2] for e in self.edges])
        self.edge_scales = np.array([e[3] for e in self.edges])
        previous = Path.cwd()
        try:
            os.chdir(ROOT)
            self.robot = p.loadURDF("assets/dvrk_psm/psm.urdf", basePosition=[0, -0.4864, 0.22],
                                    useFixedBase=True, flags=p.URDF_MAINTAIN_LINK_ORDER)
        finally: os.chdir(previous)
        self.joints = [i for i in range(p.getNumJoints(self.robot)) if p.getJointInfo(self.robot,i)[2] != p.JOINT_FIXED]
        self.joint_names = [p.getJointInfo(self.robot,i)[1].decode() for i in range(p.getNumJoints(self.robot))]
        self.arm, self.jaw = [0,0,0.175,0,0,0], math.radians(65)/2
        for i, value in zip(self.joints,self.joint_targets()): p.resetJointState(self.robot,i,value)
        self.orientation = p.getLinkState(self.robot,8,computeForwardKinematics=True)[5]
        self.arm = self.solve([0.0105, c.shift_y_m, 0.025])
        for i, value in zip(self.joints,self.joint_targets()): p.resetJointState(self.robot,i,value)
        for i in (6,7): p.changeDynamics(self.robot,i,lateralFriction=1.2,rollingFriction=0.0002,spinningFriction=0.0002)
        if self.gui:
            p.configureDebugVisualizer(p.COV_ENABLE_GUI,0)
            p.resetDebugVisualizerCamera(0.17,35,-48,[0,c.shift_y_m,0.009])
            p.addUserDebugText("A autorizar | P pausa | R continuar | S parada",[-0.05,0.035,0.004],textSize=1)
        self.positions = self.initial[:]
        self.reference_lengths = { (a,b): rest for a,b,rest,_,axial in self.edges if axial }
        self.advance(300, monitor=False)
        self.reference_positions = self.positions[:]
        self.reference_lengths = {(a,b): norm(sub(self.positions[a],self.positions[b]))
                                   for a,b,_,_,axial in self.edges if axial}
        self.initial_visibility = self.visibility()
        self.update_visual()
        self.lost_grasp_steps = 0

    joint_targets = DvrkScene.joint_targets
    solve = DvrkScene.solve

    def tip(self): return p.getLinkState(self.robot,8,computeForwardKinematics=True)[4]

    def stop(self, reason):
        self.supervisor.stop(reason,self.steps)
        if self.stop_pose is None:
            self.stop_pose = self.tip()
            self.stop_commands = self.joint_targets()[:]

    def springs(self):
        states = np.array([p.getBasePositionAndOrientation(b)[0] for b in self.nodes])
        velocities = np.array([p.getBaseVelocity(b)[0] for b in self.nodes])
        if not np.isfinite(states).all() or not np.isfinite(velocities).all():
            raise FloatingPointError("Non-finite tissue state; simulation is invalid")
        forces = np.zeros_like(states)
        c = self.cfg
        delta = states[self.edge_b]-states[self.edge_a]
        lengths = np.linalg.norm(delta,axis=1)
        directions = delta/np.maximum(lengths[:,None],1e-9)
        speeds = np.sum((velocities[self.edge_b]-velocities[self.edge_a])*directions,axis=1)
        magnitudes = c.spring_n_per_m*self.edge_scales*(lengths-self.rest_lengths)+c.damping_ns_per_m*speeds
        edge_forces = directions*magnitudes[:,None]
        np.add.at(forces,self.edge_a,edge_forces)
        np.add.at(forces,self.edge_b,-edge_forces)
        core_pos,core_orn = p.getBasePositionAndOrientation(self.grip_core)
        core_linear,core_angular = p.getBaseVelocity(self.grip_core)
        for j,offset in enumerate(self.grip_offsets):
            i = len(self.nodes)-c.sectors+j
            anchor = p.multiplyTransforms(core_pos,core_orn,offset,[0,0,0,1])[0]
            anchor_velocity = add(core_linear,cross(core_angular,sub(anchor,core_pos)))
            force = 8.0*(np.array(anchor)-states[i])+0.003*(np.array(anchor_velocity)-velocities[i])
            forces[i] += force
            p.applyExternalForce(self.grip_core,-1,(-force).tolist(),anchor,p.WORLD_FRAME)
        for i,b in enumerate(self.nodes):
            if i >= c.sectors: p.applyExternalForce(b,-1,forces[i].tolist(),states[i].tolist(),p.WORLD_FRAME)
        self.positions = [tuple(x) for x in states]

    def read_metrics(self):
        self.positions = [p.getBasePositionAndOrientation(b)[0] for b in self.nodes]
        contacts = [c for c in p.getContactPoints(bodyA=self.robot) if c[2] in self.node_set or c[2] == self.grip_core]
        total, normal, links = [0.,0.,0.], 0., set()
        for c in contacts:
            if c[9] <= 0: continue
            links.add(c[3]); normal += c[9]
            for k in range(3): total[k] += c[7][k]*c[9] + c[11][k]*c[10] + c[13][k]*c[12]
        self.force, self.normal = norm(total), normal
        self.strain = max(0.,max(norm(sub(self.positions[a],self.positions[b]))/rest - 1
                                  for (a,b),rest in self.reference_lengths.items()))
        self.displacement = max(norm(sub(a,b)) for a,b in zip(self.positions,self.reference_positions))
        self.bilateral = {6,7}.issubset(links)
        return contacts

    def poll_operator(self):
        if not self.gui: return
        for key, state in p.getKeyboardEvents().items():
            if not state & p.KEY_WAS_TRIGGERED: continue
            if key in (ord('a'),ord('A')): self.supervisor.authorize("operator_keyboard",self.steps)
            if key in (ord('p'),ord('P')): self.supervisor.pause(self.steps)
            if key in (ord('r'),ord('R')): self.supervisor.resume(self.steps)
            if key in (ord('s'),ord('S'),27): self.stop("operator_stop")

    def advance(self, count, monitor=True):
        for _ in range(count):
            start = time.perf_counter()
            self.poll_operator()
            self.springs()
            p.setJointMotorControlArray(self.robot,self.joints,p.POSITION_CONTROL,
                      targetPositions=self.joint_targets(), forces=[100,100,100,2,2,2,0.001,0.001,100,100,100,100],
                      positionGains=[0.2]*len(self.joints),velocityGains=[1]*len(self.joints))
            p.stepSimulation()
            self.steps += 1
            if monitor:
                self.read_metrics()
                self.peak_force = max(self.peak_force,self.force)
                self.peak_normal = max(self.peak_normal,self.normal)
                self.peak_strain = max(self.peak_strain,self.strain)
                if self.phase in ("Traccionar","Mantener exposicion") and self.bilateral:
                    self.grasp_contact_steps += 1
                    self.lost_grasp_steps = 0
                elif self.phase in ("Traccionar","Mantener exposicion"):
                    self.lost_grasp_steps += 1
                if self.supervisor.state in ("RUNNING","PAUSED"):
                    if self.force > self.cfg.force_limit_n: self.stop("force_limit")
                    elif self.normal > self.cfg.normal_force_limit_n: self.stop("grip_compression_limit")
                    elif self.strain > self.cfg.strain_limit: self.stop("strain_limit")
                    elif self.lost_grasp_steps >= 50: self.stop("grasp_lost")
                    elif any(c[9] > 0.005 and c[1] in (self.node_set | {self.robot,self.grip_core})
                             for c in p.getContactPoints(bodyB=self.protected)):
                        self.stop("protected_region")
                    elif any(c[9] > 0.01 for c in p.getContactPoints(self.robot,self.floor)):
                        self.stop("instrument_floor_contact")
                if self.supervisor.state == "STOPPED":
                    if self.stop_pose is None: self.stop_pose = self.tip()
                    self.max_stop_drift = max(self.max_stop_drift,norm(sub(self.tip(),self.stop_pose)))
                    self.max_stopped_command_delta = max(self.max_stopped_command_delta,
                        max(abs(a-b) for a,b in zip(self.stop_commands,self.joint_targets())))
                if self.steps % 50 == 0:
                    self.samples.append({"time_s":self.steps*DT,"phase":self.phase,"state":self.supervisor.state,
                                         "traction_n":self.force,"normal_contact_sum_n":self.normal,
                                         "max_axial_tensile_strain":self.strain,"max_displacement_mm":self.displacement*1000,
                                         "bilateral_contact":self.bilateral,"tip_m":self.tip(),
                                         "visible_fraction":self.visibility()})
            if self.record and self.steps % 100 == 0: self.capture()
            if self.gui and self.steps % 50 == 0: self.update_visual()
            if self.realtime: time.sleep(max(0,DT-(time.perf_counter()-start)))

    def move(self, point, seconds):
        origin, goal = self.arm[:], self.solve(point)
        count = round(seconds/DT)
        i = 0
        while i < count and self.supervisor.state != "STOPPED":
            if self.phase == "Traccionar":
                elapsed = self.motion_steps*DT
                if self.stop_at is not None and elapsed >= self.stop_at:
                    self.stop("scripted_operator_stop"); break
                if self.pause_at is not None and elapsed >= self.pause_at and not self.pause_test_done:
                    self.supervisor.pause(self.steps)
                    before = self.arm[:]
                    self.advance(200)
                    self.pause_command_drift = max(abs(a-b) for a,b in zip(before,self.arm))
                    self.pause_test_done = True
                    self.supervisor.resume(self.steps)
            if self.supervisor.state == "PAUSED":
                self.advance(1); continue
            if self.supervisor.state != "RUNNING": return
            i += 1
            blend = (i/count)**2*(3-2*i/count)
            self.arm = [a+(b-a)*blend for a,b in zip(origin,goal)]
            self.trajectory_command_steps += 1
            if self.phase == "Traccionar": self.motion_steps += 1
            self.advance(1)

    @staticmethod
    def ray_triangle(origin, direction, a, b, c):
        e1,e2 = sub(b,a),sub(c,a)
        h = cross(direction,e2); determinant = dot(e1,h)
        if abs(determinant) < 1e-14: return False
        inv = 1/determinant; s = sub(origin,a); u = inv*dot(s,h)
        if u < 0 or u > 1: return False
        q = cross(s,e1); v = inv*dot(direction,q)
        if v < 0 or u+v > 1: return False
        t = inv*dot(e2,q)
        return 0 < t < 0.999

    def visibility(self):
        """25 fixed camera-to-ROI rays against the continuous deforming surface.

        Also includes native rigid-body occluders, such as the instrument.
        This is geometric ground truth, not a learned vision model.
        """
        rigid = p.rayTestBatch([self.eye]*len(self.roi_points),self.roi_points)
        visible = 0
        for target, hit in zip(self.roi_points,rigid):
            if hit[0] not in (-1,self.roi) and hit[0] not in self.node_set: continue
            direction = sub(target,self.eye)
            if not any(self.ray_triangle(self.eye,direction,self.positions[a],self.positions[b],self.positions[c])
                       for a,b,c in self.faces): visible += 1
        return visible/len(self.roi_points)

    def update_visual(self):
        if self.visual_body is not None: p.removeBody(self.visual_body)
        indices = [i for face in self.faces for i in face]
        shape = p.createVisualShape(p.GEOM_MESH,vertices=self.positions,indices=indices,
                                    rgbaColor=[0.9,0.48,0.52,1],visualFramePosition=[0,0,0])
        self.visual_body = p.createMultiBody(0,-1,shape,[0,0,0])

    def capture(self):
        self.update_visual()
        view = p.computeViewMatrixFromYawPitchRoll([0,self.cfg.shift_y_m,0.009],0.15,30,-50,0,2)
        projection = p.computeProjectionMatrixFOV(42,640/480,0.0005,2)
        pixels = p.getCameraImage(640,480,view,projection,renderer=p.ER_TINY_RENDERER)[2]
        raw = pixels.tobytes() if hasattr(pixels,"tobytes") else bytes(pixels)
        image = Image.frombytes("RGBA",(640,480),raw).convert("RGB")
        # A second view uses the same fixed optical center as the visibility rays.
        top_view = p.computeViewMatrix(self.eye,self.roi_center,[0,1,0])
        top_projection = p.computeProjectionMatrixFOV(29,200/160,0.0005,1)
        top_pixels = p.getCameraImage(200,160,top_view,top_projection,renderer=p.ER_TINY_RENDERER)[2]
        top_raw = top_pixels.tobytes() if hasattr(top_pixels,"tobytes") else bytes(top_pixels)
        image.paste(Image.frombytes("RGBA",(200,160),top_raw).convert("RGB"),(430,310))
        draw = ImageDraw.Draw(image)
        draw.rectangle((430,290,630,310),fill=(24,42,52))
        draw.text((436,294),"Camara de medida",fill="white")
        draw.rectangle((0,0,640,65),fill=(24,42,52))
        draw.text((12,8),"dVRK | Apendice sintetico masa-muelles | Sin validacion clinica",fill="white")
        draw.text((12,26),self.phase+" | "+self.supervisor.state,fill=(160,230,190))
        if hasattr(self,"force"):
            draw.text((12,44),f"Traccion {self.force:.3f} N | Deformacion axial {self.strain*100:.1f}% | Visible {self.visibility()*100:.0f}%",fill="white")
        self.frames.append(image)

    def run(self, auto_authorize=False):
        started = time.perf_counter()
        self.setup()
        if auto_authorize: self.supervisor.authorize("scripted_test_authorization",self.steps)
        elif self.gui:
            self.phase = "Esperar autorizacion (A)"
            while self.supervisor.state == "WAITING_AUTHORIZATION": self.advance(1)
        if self.supervisor.state == "RUNNING":
            self.phase = "Aproximar"
            print("Aproximar al extremo del tejido",flush=True)
            center = p.getBasePositionAndOrientation(self.grip_core)[0]
            self.grasp_start = center
            # Tip below distal center; jaws close around the actual spring nodes.
            self.move([center[0]-0.001,center[1],max(0.0012,center[2]-0.0012)],0.8)
            if self.supervisor.state == "RUNNING":
                self.phase = "Cerrar mordazas"
                print("Cerrar mordazas",flush=True)
                initial = self.jaw
                i = 0
                while i < 400:
                    if self.supervisor.state == "STOPPED": break
                    if self.supervisor.state != "RUNNING": self.advance(1); continue
                    i += 1
                    self.jaw = initial if self.no_grip else initial*(1-i/400)
                    self.advance(1)
                self.advance(150)
                self.ever_grasped = self.bilateral
                if not self.ever_grasped: self.stop("grasp_not_established")
            if self.supervisor.state == "RUNNING":
                self.phase = "Traccionar"
                print("Traccionar con supervision",flush=True)
                goal = [center[0]-0.001,center[1]+0.012,center[2]+0.010]
                if self.toward_protected: goal = [center[0]-0.001,self.protected_center[1],center[2]+0.005]
                self.move(goal,1.8)
            if self.supervisor.state == "RUNNING":
                self.phase = "Mantener exposicion"
                for _ in range(500):
                    if self.supervisor.state == "STOPPED": break
                    self.advance(1)
                if self.supervisor.state == "RUNNING": self.supervisor.transition("COMPLETED","trajectory_finished",self.steps)
        if self.supervisor.state == "STOPPED":
            self.phase = "Parada enclavada"
            self.advance(250)
        self.read_metrics()
        final_visibility = self.visibility()
        hold_samples = [s["visible_fraction"] for s in self.samples if s["phase"] == "Mantener exposicion"]
        min_hold_visibility = min(hold_samples) if hold_samples else 0.0
        success = (self.supervisor.state == "COMPLETED" and self.ever_grasped and self.bilateral
                   and min_hold_visibility >= self.cfg.visibility_goal and final_visibility > self.initial_visibility
                   and self.peak_force <= self.cfg.force_limit_n and self.peak_strain <= self.cfg.strain_limit
                   and self.peak_normal <= self.cfg.normal_force_limit_n)
        tool_constraints = sum(self.robot in (p.getConstraintInfo(p.getConstraintUniqueId(i))[0],
                                               p.getConstraintInfo(p.getConstraintUniqueId(i))[2])
                               for i in range(p.getNumConstraints()))
        report = {"schema_version":1,"model":"hybrid synthetic mass-spring appendix with solid distal grip core; no anatomical calibration",
                  "measured_at_utc":datetime.now(timezone.utc).isoformat(),
                  "source_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  "dvrk_controller_sha256":hashlib.sha256((ROOT/"src/dvrk_pick_place.py").read_bytes()).hexdigest(),
                  "numpy_version":np.__version__,
                  "config":asdict(self.cfg),"mode":"GUI" if self.gui else "DIRECT","physics_hz":1/DT,
                  "success":success,"state":self.supervisor.state,"stop_reason":self.supervisor.reason,
                  "authorization":self.supervisor.events,"initial_visible_fraction":self.initial_visibility,
                  "final_visible_fraction":final_visibility,"ever_bilateral_grasp":self.ever_grasped,
                  "min_hold_visible_fraction":min_hold_visibility,"visibility_samples_during_hold":len(hold_samples),
                  "final_bilateral_grasp":self.bilateral,"bilateral_retraction_steps":self.grasp_contact_steps,
                  "peak_resultant_contact_force_n":self.peak_force,"peak_normal_contact_sum_n":self.peak_normal,
                  "peak_axial_tensile_strain":self.peak_strain,"final_max_node_displacement_mm":self.displacement*1000,
                  "stop_tip_drift_mm":self.max_stop_drift*1000,"pause_command_drift":getattr(self,"pause_command_drift",None),
                  "trajectory_command_steps":self.trajectory_command_steps,
                  "max_stopped_command_delta":self.max_stopped_command_delta,
                  "tool_attachment_constraints":tool_constraints,"solid_grip_core":True,
                  "camera_eye_m":self.eye,"roi_points_m":self.roi_points,"surface_nodes":len(self.nodes),
                  "surface_faces":len(self.faces),"spring_edges":len(self.edges),
                  "sensor_sample_period_s":0.05,"contact_and_guard_period_s":DT,
                  "steps":self.steps,"simulated_seconds":self.steps*DT,
                  "wall_seconds":time.perf_counter()-started,"samples":self.samples,
                  "limits_note":"Engineering test limits only; not safe human tissue thresholds.",
                  "force_note":"Resultant of native rigid contact normal and friction forces on the instrument; no soft-body placeholder force.",
                  "deformation_note":"Maximum positive axial spring extension relative to settled shape; not a tissue damage metric.",
                  "visibility_note":"25 fixed rays against deforming surface triangles and rigid occluders; not image perception."}
        return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gui",action="store_true")
    parser.add_argument("--realtime",action="store_true")
    parser.add_argument("--auto-authorize",action="store_true")
    parser.add_argument("--no-grip",action="store_true")
    parser.add_argument("--stop-at",type=float)
    parser.add_argument("--pause-at",type=float)
    parser.add_argument("--force-limit",type=float,default=0.25)
    parser.add_argument("--normal-limit",type=float,default=0.8)
    parser.add_argument("--strain-limit",type=float,default=0.65)
    parser.add_argument("--stiffness",type=float,default=1.8)
    parser.add_argument("--shift-y",type=float,default=0)
    parser.add_argument("--toward-protected",action="store_true",help="Intentional protected-region violation for testing only")
    parser.add_argument("--record",type=Path)
    parser.add_argument("--output",type=Path,default=ROOT/"results/appendix/latest.json")
    args = parser.parse_args()
    if min(args.force_limit,args.normal_limit,args.strain_limit,args.stiffness) <= 0: parser.error("Limits and stiffness must be positive")
    if any(v is not None and v < 0 for v in (args.stop_at,args.pause_at)): parser.error("Event times cannot be negative")
    cfg = TissueConfig(spring_n_per_m=args.stiffness,force_limit_n=args.force_limit,
                       normal_force_limit_n=args.normal_limit,strain_limit=args.strain_limit,shift_y_m=args.shift_y)
    scene = ExposureScene(cfg,args.gui,args.realtime,bool(args.record),args.stop_at,args.pause_at,args.no_grip,args.toward_protected)
    try:
        result = scene.run(args.auto_authorize)
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(json.dumps(result,indent=2,allow_nan=False),encoding="utf-8")
        if args.record and scene.frames:
            args.record.parent.mkdir(parents=True,exist_ok=True)
            scene.frames[0].save(args.record,save_all=True,append_images=scene.frames[1:],duration=100,loop=0)
            scene.frames[-1].save(args.record.with_suffix(".png"))
        print(json.dumps({k:v for k,v in result.items() if k != "samples"},indent=2),flush=True)
    finally: p.disconnect(scene.client)
    return 0 if result["success"] else 1


if __name__ == "__main__": raise SystemExit(main())
