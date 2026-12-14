"""Two real PSM models: exposure plus supervised blunt contact on a compliant target.

Engineering phantom only. No tissue cutting, energy delivery or clinical protocol.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict
import hashlib
import json
import math
import os
from pathlib import Path
import time

import numpy as np
import pybullet as p
from PIL import Image, ImageDraw

from adaptive_exposure import AdaptiveExposure, Scenario
from synthetic_appendix import DT, ROOT, TissueConfig, norm, sub
from dvrk_pick_place import DvrkScene


class WorkingArm:
    joint_targets = DvrkScene.joint_targets
    solve = DvrkScene.solve

    def __init__(self):
        previous = Path.cwd()
        try:
            os.chdir(ROOT)
            self.robot = p.loadURDF('assets/dvrk_psm/psm.urdf',
                                   basePosition=[-0.035,0.4864,0.22],
                                   baseOrientation=p.getQuaternionFromEuler([0,0,math.pi]),
                                   useFixedBase=True, flags=p.URDF_MAINTAIN_LINK_ORDER)
        finally: os.chdir(previous)
        self.joints = [i for i in range(p.getNumJoints(self.robot))
                       if p.getJointInfo(self.robot,i)[2] != p.JOINT_FIXED]
        self.joint_names = [p.getJointInfo(self.robot,i)[1].decode()
                            for i in range(p.getNumJoints(self.robot))]
        self.arm, self.jaw = [0,0,0.175,0,0,0], 0.
        for i,q in zip(self.joints,self.joint_targets()): p.resetJointState(self.robot,i,q)
        self.orientation = p.getLinkState(self.robot,8,computeForwardKinematics=True)[5]
        self.arm = self.solve([-0.012,0.008,0.032])
        for i,q in zip(self.joints,self.joint_targets()): p.resetJointState(self.robot,i,q)
        for i in (6,7): p.changeVisualShape(self.robot,i,rgbaColor=[0.35,0.65,0.85,1])
        self.rcm_initial = p.getLinkState(self.robot,13,computeForwardKinematics=True)[4]

    def tip(self): return p.getLinkState(self.robot,8,computeForwardKinematics=True)[4]

    def drive(self):
        p.setJointMotorControlArray(self.robot,self.joints,p.POSITION_CONTROL,
            targetPositions=self.joint_targets(),forces=[100,100,100,2,2,2,0.001,0.001,100,100,100,100],
            positionGains=[0.2]*len(self.joints),velocityGains=[1]*len(self.joints))


class BimanualExposure(AdaptiveExposure):
    def __init__(self,*args,work_force_limit=0.08,stop_work_at=None,
                 work_enabled=True,inject_guard=None,**kwargs):
        self.worker = None
        self.work_force_limit = work_force_limit
        self.stop_work_at = stop_work_at
        self.work_enabled = work_enabled
        self.inject_guard = inject_guard
        self.work_steps = 0
        self.work_commands = 0
        self.work_samples = []
        self.work_events = []
        self.peak_work_force = 0.
        self.peak_pad_displacement = 0.
        self.peak_rcm_error = 0.
        self.min_arm_clearance = float('inf')
        self.second_stop_pose = None
        self.second_stop_commands = None
        self.second_stop_drift = 0.
        self.second_stopped_delta = 0.
        self.work_complete = False
        self.work_active = False
        self.raw_work_visibility = []
        self.work_exposure = []
        self.pad_contacts = 0
        self.work_lost_grasp = 0
        self.context_visibility = []
        self.contact_stereo = None
        self.camera_events = []
        super().__init__(*args,**kwargs)
        if self.gui: p.configureDebugVisualizer(p.COV_ENABLE_KEYBOARD_SHORTCUTS,0)

    def setup(self):
        super().setup()
        self.worker = WorkingArm()
        # A spring-supported rigid patch stands for a compliant work surface.
        # It is not mesoappendix anatomy, and is never connected to either arm.
        self.pad_anchor = np.array(self.roi_center)+[0,0,0.0010]
        self.pad = DvrkScene.box([0.002,0.0015,0.0005],self.pad_anchor.tolist(),
                                [0.82,0.3,0.36,1],0.0002)
        # Separate benchmark work surface: no coupling to the retracted tube.
        # Keep these exclusions constant, including throughout work and stop.
        for body in self.nodes+[self.grip_core]: p.setCollisionFilterPair(self.pad,body,-1,-1,0)
        for link in range(-1,p.getNumJoints(self.robot)):
            p.setCollisionFilterPair(self.pad,self.robot,-1,link,0)
        p.changeDynamics(self.pad,-1,lateralFriction=0.6,linearDamping=0.1,angularDamping=0.9)
        self.pad_k = 15.
        # Visible port collars mark the model's native RCM, without claiming an
        # abdominal wall or insertion canal collision model.
        self.ports = []
        for robot,color in ((self.robot,[0.25,0.5,0.7,1]),(self.worker.robot,[0.75,0.55,0.25,1])):
            center = p.getLinkState(robot,13,computeForwardKinematics=True)[4]
            shape = p.createVisualShape(p.GEOM_SPHERE,radius=0.006,rgbaColor=color)
            self.ports.append(p.createMultiBody(0,-1,shape,center))
        self.retractor_rcm = p.getLinkState(self.robot,13,computeForwardKinematics=True)[4]

    def stop(self,reason):
        super().stop(reason)
        if self.worker is not None and self.second_stop_pose is None:
            self.second_stop_pose = self.worker.tip()
            self.second_stop_commands = self.worker.joint_targets()[:]

    def springs(self):
        # Every parent physics path calls this hook, including adaptive settling
        # intervals that call ExposureScene.advance directly.
        super().springs()
        if self.worker is not None:
            self.worker.drive()
            pos,orn = p.getBasePositionAndOrientation(self.pad)
            vel,angular = p.getBaseVelocity(self.pad)
            force = self.pad_k*(self.pad_anchor-np.array(pos))-0.015*np.array(vel)
            force[2] += 0.0002*9.81
            p.applyExternalForce(self.pad,-1,force.tolist(),pos,p.WORLD_FRAME)
            p.applyExternalTorque(self.pad,-1,(-0.00000002*np.array(p.getEulerFromQuaternion(orn))
                                             -0.000000002*np.array(angular)).tolist(),p.WORLD_FRAME)

    def visibility(self):
        if self.worker is None: return super().visibility()
        return self.surface_visibility(False)

    def tissue_exposure(self):
        return self.surface_visibility(True)

    def surface_visibility(self,ignore_worker):
        rigid = p.rayTestBatch([self.eye]*len(self.roi_points),self.roi_points)
        visible = 0
        for target,hit in zip(self.roi_points,rigid):
            accepted = {-1,self.roi,self.pad}
            if ignore_worker: accepted.add(self.worker.robot)
            if hit[0] not in accepted and hit[0] not in self.node_set: continue
            direction = sub(target,self.eye)
            if not any(self.ray_triangle(self.eye,direction,self.positions[a],self.positions[b],self.positions[c])
                       for a,b,c in self.faces): visible += 1
        return visible/len(self.roi_points)

    def context_view(self):
        # Native and deformable occlusion on a ring around the instrument's
        # intended contact area. The contact point itself can be tool-occluded.
        points = [(np.array(self.roi_center)+[.006*math.cos(t),.006*math.sin(t),.00016]).tolist()
                  for t in np.linspace(0,2*math.pi,16,endpoint=False)]
        hits = p.rayTestBatch([self.eye]*len(points),points)
        visible = 0
        for target,hit in zip(points,hits):
            if hit[0] not in (-1,self.floor,self.roi,self.pad) and hit[0] not in self.node_set: continue
            if not any(self.ray_triangle(self.eye,sub(target,self.eye),self.positions[a],self.positions[b],self.positions[c])
                       for a,b,c in self.faces): visible += 1
        return visible/len(points)

    def reframe_virtual_camera(self):
        """Viewpoint selection only, not a physical ECM controller.

        Evaluates virtual views without moving tissue or either instrument.
        """
        previous = self.eye[:]
        candidates = []
        for dx,dy in ((.03,0),(-.03,0),(0,.03),(0,-.03),(.025,.025),(.025,-.025),(-.025,.025),(-.025,-.025)):
            self.eye = [self.roi_center[0]+dx,self.roi_center[1]+dy,.15]
            exposure,context = self.tissue_exposure(),self.context_view()
            if exposure >= self.cfg.visibility_goal and context >= .5:
                candidates.append((context+.1*exposure-.1*norm(sub(self.eye,previous)),self.eye[:]))
        self.eye = previous
        if not candidates: return False
        self.eye = max(candidates,key=lambda item:item[0])[1]
        self.camera_events.append({'step':self.steps,'old_eye_m':previous,'new_eye_m':self.eye[:],
                                   'kind':'virtual viewpoint reframe; no ECM kinematics'})
        return True

    def read_metrics(self):
        contacts = super().read_metrics()
        if self.worker is None: return contacts
        work_contacts = [c for c in p.getContactPoints(self.worker.robot,self.pad) if c[9] > 0]
        force = sum(c[9] for c in work_contacts)
        self.peak_work_force = max(self.peak_work_force,force)
        displacement = norm(sub(p.getBasePositionAndOrientation(self.pad)[0],self.pad_anchor))
        self.peak_pad_displacement = max(self.peak_pad_displacement,displacement)
        rcm = p.getLinkState(self.worker.robot,13,computeForwardKinematics=True)[4]
        self.peak_rcm_error = max(self.peak_rcm_error,norm(sub(rcm,self.worker.rcm_initial)),
                                norm(sub(p.getLinkState(self.robot,13,computeForwardKinematics=True)[4],self.retractor_rcm)))
        running = self.supervisor.state in ('RUNNING','PAUSED')
        arm_contacts = p.getContactPoints(self.robot,self.worker.robot)
        if self.steps % 20 == 0:
            near = p.getClosestPoints(self.robot,self.worker.robot,0.01)
            if near: self.min_arm_clearance = min(self.min_arm_clearance,min(c[8] for c in near))
            if running and near and min(c[8] for c in near) < .0005: self.stop('interarm_clearance')
        if running:
            if any(c[9] > 0.002 for c in arm_contacts): self.stop('interarm_contact')
            elif any(c[9] > 0.002 for c in p.getContactPoints(self.worker.robot,self.protected)):
                self.stop('working_arm_protected_region')
            elif any(c[9] > 0.01 for c in p.getContactPoints(self.worker.robot,self.floor)):
                self.stop('working_arm_floor_contact')
            elif any(c[9] > .005 and c[2] in (self.node_set | {self.grip_core})-getattr(self,'permitted_work_nodes',set())
                     for c in p.getContactPoints(bodyA=self.worker.robot)):
                self.stop('working_arm_unintended_tissue_contact')
            elif force > self.work_force_limit: self.stop('working_force_limit')
            elif displacement > 0.002: self.stop('working_patch_displacement')
            elif self.peak_rcm_error > 0.001: self.stop('rcm_drift')
        if self.work_active:
            self.work_steps += 1
            self.pad_contacts += int(force >= 0.001)
            self.work_lost_grasp = 0 if self.bilateral else self.work_lost_grasp+1
            if running and self.work_lost_grasp >= 50: self.stop('bimanual_grasp_lost')
            if running and self.stop_work_at is not None and self.work_steps*DT >= self.stop_work_at:
                self.stop('scripted_bimanual_operator_stop')
            if self.steps % 50 == 0:
                exposure,raw = self.tissue_exposure(),self.visibility()
                context = self.context_view()
                if running and (context < .5 or exposure < self.cfg.visibility_goal):
                    if self.reframe_virtual_camera():
                        exposure,raw,context = self.tissue_exposure(),self.visibility(),self.context_view()
                self.context_visibility.append(context)
                self.work_exposure.append(exposure); self.raw_work_visibility.append(raw)
                self.work_samples.append({'step':self.steps,'phase':self.phase,'normal_contact_n':force,
                    'patch_displacement_mm':displacement*1000,'tip_m':self.worker.tip(),
                    'tissue_exposure_fraction':exposure,'raw_visible_fraction':raw,
                    'surrounding_context_visible_fraction':context,
                    'bilateral_retractor_grasp':self.bilateral,'state':self.supervisor.state})
                if running and exposure < self.cfg.visibility_goal: self.stop('bimanual_exposure_lost')
                elif running and context < .4: self.stop('working_context_occluded')
        if self.supervisor.state == 'STOPPED':
            if self.second_stop_pose is None: self.stop(self.supervisor.reason)
            self.second_stop_drift = max(self.second_stop_drift,norm(sub(self.worker.tip(),self.second_stop_pose)))
            self.second_stopped_delta = max(self.second_stopped_delta,
                max(abs(a-b) for a,b in zip(self.worker.joint_targets(),self.second_stop_commands)))
        return contacts

    def worker_move(self,point,seconds=0.30):
        if self.supervisor.state != 'RUNNING': return
        start = self.worker.arm[:]
        try: end = self.worker.solve(point)
        except ValueError: self.stop('working_arm_workspace'); return
        count = round(seconds/DT)
        i = 0
        while i < count and self.supervisor.state != 'STOPPED':
            if self.supervisor.state != 'RUNNING': self.advance(1); continue
            i += 1; t = i/count; blend = t*t*(3-2*t)
            self.worker.arm = [a+(b-a)*blend for a,b in zip(start,end)]
            self.work_commands += 1
            self.advance(1)

    def perform_work(self):
        self.work_active = True
        self.phase = 'Segundo brazo: aproximar'
        print(self.phase,flush=True)
        if not self.work_enabled: self.stop('working_task_not_authorized'); return
        # Targets are selected from the observed compliant patch, not a fixed
        # world trajectory. Hover, touch under feedback, then withdraw.
        pos = np.array(p.getBasePositionAndOrientation(self.pad)[0])
        if self.inject_guard in ('protected','interarm'):
            # Deliberately unsafe command in validation only: exercise native
            # contact detection. The normal policy never requests this target.
            goal = self.protected_center if self.inject_guard == 'protected' else self.tip()
            self.worker_move((np.array(goal)+[0,0,0.012]).tolist(),0.45)
            self.worker_move(list(goal),0.45)
            if self.supervisor.state == 'RUNNING': self.stop('fault_injection_not_detected')
            return
        self.worker_move((pos+[0,0,0.009]).tolist(),0.55)
        for offset in (-0.0007,0.0007):
            if self.supervisor.state != 'RUNNING': break
            self.phase = 'Segundo brazo: contacto romo'
            current = np.array(p.getBasePositionAndOrientation(self.pad)[0])
            goal = current+[offset,0,0.004]
            self.worker_move(goal.tolist(),0.22)
            contact_start = self.pad_contacts
            # Incremental descent, re-reading contact after every physics step.
            for _ in range(22):
                if self.supervisor.state != 'RUNNING': break
                native = p.getContactPoints(self.worker.robot,self.pad)
                if sum(c[9] for c in native) >= 0.001: break
                goal[2] -= 0.0002
                self.worker_move(goal.tolist(),0.035)
            if self.supervisor.state != 'RUNNING': break
            self.advance(100)
            event = {'step':self.steps,'target_m':current.tolist(),
                     'contact_steps':self.pad_contacts-contact_start,'tip_m':self.worker.tip()}
            self.work_events.append(event)
            if event['contact_steps'] < 70: self.stop('working_contact_not_established'); break
            self.phase = 'Segundo brazo: retirar'
            self.worker_move((current+[offset,0,0.009]).tolist(),0.30)
        if self.supervisor.state == 'RUNNING':
            self.worker_move((pos+[-0.012,0.008,0.032]).tolist(),0.5)
            self.work_complete = len(self.work_events) == 2 and all(e['contact_steps'] >= 70 for e in self.work_events)
        self.work_active = False

    def move(self,point,seconds):
        super().move(point,seconds)
        if self.phase == 'Traccionar' and self.supervisor.state == 'RUNNING':
            self.perform_work()

    def run(self,auto_authorize=False):
        result = super().run(auto_authorize)
        result['exposure_task_success'] = result['success']
        result['success'] = bool(result['success'] and self.work_complete)
        result.update({'bimanual_source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'active_psm_arms':2,'working_tool':'second unchanged PSM gripper, closed jaws as blunt contact surrogate',
            'work_surface':'spring-supported rigid patch, not anatomical mesoappendix',
            'work_complete':self.work_complete,'work_events':self.work_events,'work_samples':self.work_samples,
            'virtual_camera_reframes':self.camera_events,
            'peak_working_normal_force_n':self.peak_work_force,'work_force_limit_n':self.work_force_limit,
            'peak_patch_displacement_mm':self.peak_pad_displacement*1000,
            'working_trajectory_command_steps':self.work_commands,
            'min_tissue_exposure_during_work':min(self.work_exposure,default=0),
            'min_raw_visibility_during_work':min(self.raw_work_visibility,default=0),
            'min_surrounding_context_visibility':min(self.context_visibility,default=0),
            'visibility_metrics_note':'Tissue exposure excludes the working arm. Raw ROI rays include both tools and may reach zero at contact; surrounding context uses 16 separate rays and must remain >=0.4.',
            'minimum_observed_interarm_clearance_mm':None if math.isinf(self.min_arm_clearance) else self.min_arm_clearance*1000,
            'peak_rcm_drift_mm':self.peak_rcm_error*1000,
            'working_stop_tip_drift_mm':self.second_stop_drift*1000,
            'working_max_stopped_command_delta':self.second_stopped_delta,
            'total_tool_attachment_constraints':sum(
                any(robot in (p.getConstraintInfo(p.getConstraintUniqueId(i))[0],p.getConstraintInfo(p.getConstraintUniqueId(i))[2])
                    for robot in (self.robot,self.worker.robot)) for i in range(p.getNumConstraints())),
            'scope_note':'Two classic PSMs, fixed virtual camera, simulator state feedback; no cutting, sealing, bleeding, anatomy validation or full Xi.'})
        return result

    def capture(self):
        super().capture()
        if self.worker is None: return
        draw = ImageDraw.Draw(self.frames[-1])
        draw.rectangle((0,65,640,104),fill=(24,42,52))
        draw.text((12,69),'2 PSM | 1 mantiene exposicion | 2 contacto romo y retirada',fill=(180,220,250))
        draw.text((12,86),f'Contacto brazo 2 max: {self.peak_work_force:.4f} N | Contactos: {len(self.work_events)}/2',fill='white')
        if self.work_active and self.pad_contacts >= 20 and self.contact_stereo is None:
            self.contact_stereo = self.stereo_image()

    def stereo_image(self):
        """Two perspective renders, 3 mm baseline; no ECM or depth estimator."""
        self.update_visual()
        result = Image.new('RGB',(800,330),(24,42,52))
        projection = p.computeProjectionMatrixFOV(29,400/300,.0005,1)
        for index,offset in enumerate((-.0015,.0015)):
            eye = (np.array(self.eye)+[offset,0,0]).tolist()
            target = (np.array(self.roi_center)+[offset,0,.003]).tolist()
            view = p.computeViewMatrix(eye,target,[0,1,0])
            pixels = p.getCameraImage(400,300,view,projection,renderer=p.ER_TINY_RENDERER)[2]
            raw = pixels.tobytes() if hasattr(pixels,'tobytes') else bytes(pixels)
            result.paste(Image.frombytes('RGBA',(400,300),raw).convert('RGB'),(index*400,30))
        ImageDraw.Draw(result).text((12,8),'Vista virtual estereo | 2 PSM | Sin ECM ni estimacion de profundidad',fill='white')
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--gui',action='store_true')
    parser.add_argument('--auto-authorize',action='store_true')
    parser.add_argument('--no-grip',action='store_true')
    parser.add_argument('--yaw',type=float,default=0)
    parser.add_argument('--protected-side',type=int,choices=(-1,1),default=-1)
    parser.add_argument('--record',type=Path)
    parser.add_argument('--output',type=Path,default=ROOT/'results/bimanual/latest.json')
    args = parser.parse_args()
    scene = BimanualExposure(gui=args.gui,record=bool(args.record),no_grip=args.no_grip,
                             scenario=Scenario(yaw_deg=args.yaw,protected_side=args.protected_side))
    try:
        report = scene.run(args.auto_authorize)
        if args.record:
            scene.capture(); scene.frames.extend([scene.frames[-1]]*8)
            args.record.parent.mkdir(parents=True,exist_ok=True)
            scene.frames[0].save(args.record,save_all=True,append_images=scene.frames[1:],duration=100,loop=0)
            scene.frames[-1].save(args.record.with_suffix('.png'))
            scene.stereo_image().save(args.record.with_name(args.record.stem+'-stereo.png'))
            if scene.contact_stereo: scene.contact_stereo.save(args.record.with_name(args.record.stem+'-contact-stereo.png'))
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(json.dumps(report,indent=2,allow_nan=False),encoding='utf-8')
        print(json.dumps({k:report[k] for k in ('success','state','stop_reason','work_complete','work_events',
              'peak_working_normal_force_n','peak_patch_displacement_mm','peak_rcm_drift_mm','wall_seconds')},indent=2),flush=True)
    finally: p.disconnect(scene.client)
    return 0 if report['success'] else 1


if __name__ == '__main__': raise SystemExit(main())
