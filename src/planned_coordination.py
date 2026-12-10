"""Collision-aware waypoint planning in an isolated kinematic copy of the scene."""
import hashlib
import math
import os
from pathlib import Path
import numpy as np
import pybullet as p
from coordinated_exposure import CoordinatedExposure,ROOT


class PlannedCoordination(CoordinatedExposure):
    def __init__(self,*args,**kwargs):
        self.planner=None
        self.plans=[]
        self.corridor_actions=[]
        super().__init__(*args,**kwargs)

    def setup_planner(self):
        if self.planner is not None:return
        self.planner=p.connect(p.DIRECT)
        old=Path.cwd()
        try:
            os.chdir(ROOT)
            self.plan_a=p.loadURDF('assets/dvrk_psm/psm.urdf',useFixedBase=True,
                flags=p.URDF_MAINTAIN_LINK_ORDER,physicsClientId=self.planner)
            self.plan_b=p.loadURDF('assets/dvrk_psm/psm.urdf',useFixedBase=True,
                flags=p.URDF_MAINTAIN_LINK_ORDER,physicsClientId=self.planner)
        finally:os.chdir(old)
        self.plan_objects=[]

    def planner_snapshot(self):
        self.setup_planner();client=self.planner
        for clone,real in ((self.plan_a,self.robot),(self.plan_b,self.worker.robot)):
            pos,orn=p.getBasePositionAndOrientation(real)
            p.resetBasePositionAndOrientation(clone,pos,orn,physicsClientId=client)
            for i in range(p.getNumJoints(real)):
                p.resetJointState(clone,i,p.getJointState(real,i)[0],physicsClientId=client)
        for body in self.plan_objects:p.removeBody(body,physicsClientId=client)
        self.plan_objects=[]
        # Environment is a static snapshot, not another dynamic tissue solver.
        for real,half in ((self.protected,[.006,.003,.006]),(self.floor,[.060,.045,.008]),
                          (self.grip_core,[.002]*3)):
            shape=p.createCollisionShape(p.GEOM_BOX,halfExtents=half,physicsClientId=client)
            pos,orn=p.getBasePositionAndOrientation(real)
            body=p.createMultiBody(0,shape,-1,pos,orn,physicsClientId=client)
            self.plan_objects.append(body)
        permitted=getattr(self,'permitted_work_nodes',set())
        faces=[face for face in self.faces if not any(self.nodes[i] in permitted for i in face)]
        if faces:
            shape=p.createCollisionShape(p.GEOM_MESH,vertices=self.positions,
                indices=[i for face in faces for i in face],flags=p.GEOM_FORCE_CONCAVE_TRIMESH,
                physicsClientId=client)
            self.plan_objects.append(p.createMultiBody(0,shape,-1,physicsClientId=client))

    def clear_configuration(self,arm):
        values={i:q for i,q in enumerate(arm)}
        values.update({6:-self.worker.jaw,7:self.worker.jaw,9:arm[1],10:-arm[1],11:-arm[1],12:arm[1]})
        for i in self.worker.joints:p.resetJointState(self.plan_b,i,values[i],physicsClientId=self.planner)
        if p.getClosestPoints(self.plan_b,self.plan_a,.00075,physicsClientId=self.planner):return False
        for body in self.plan_objects:
            if p.getClosestPoints(self.plan_b,body,.00015,physicsClientId=self.planner):return False
        return True

    def clear_path(self,start,end):
        # Interpolate motor-space smoothstep using 31 collision samples. Online
        # guards still run at 1 ms; this is not continuous collision proof.
        return all(self.clear_configuration([a+(b-a)*t for a,b in zip(start,end)])
                   for t in np.linspace(0,1,31))

    def perform_work(self):
        # A camera ray can be clear while the instrument's shaft or jaws still
        # lack access. Check the full tool at both contact locations first.
        if not self.inject_guard:
            self.work_active=True
            for attempt in range(5):
                self.planner_snapshot()
                center=np.array(p.getBasePositionAndOrientation(self.pad)[0])
                feasible=True
                for dx in (-.0007,.0007):
                    try:q=self.worker.solve((center+[dx,0,.0004]).tolist())
                    except ValueError:feasible=False;break
                    if not self.clear_configuration(q):feasible=False;break
                if feasible:break
                if self.strain>=.5 or attempt==4:
                    self.stop('no_safe_working_corridor');break
                tip=np.array(self.tip());direction=tip-np.array(self.roi_center);direction[2]=0
                direction/=max(np.linalg.norm(direction),1e-9)
                goal=tip+direction*.001+np.array([0,0,.0008])
                self.phase='Preparar corredor bimanual'
                self.corridor_actions.append({'step':self.steps,'start_tip_m':tip.tolist(),'goal_tip_m':goal.tolist()})
                self.move(goal.tolist(),.2);self.advance(100)
                if self.supervisor.state!='RUNNING':break
            self.work_active=False
        if self.supervisor.state=='RUNNING':super().perform_work()

    def worker_move(self,point,seconds=.30):
        if self.supervisor.state!='RUNNING':return
        if self.inject_guard:
            # Deliberately bypass planning in the fault-injection controls;
            # they exercise the native runtime guards, not the planner.
            return super().worker_move(point,seconds)
        self.planner_snapshot()
        start=self.worker.arm[:];requested=np.array(point,dtype=float)
        event={'step':self.steps,'phase':self.phase,'requested_tip_m':requested.tolist(),
               'rejected_paths':0,'waypoints_m':[]}
        goals=[requested]
        if requested[2]>.006 and any(word in self.phase.lower() for word in ('aproximar','retirar')):
            goals += [requested+[dx,dy,0] for dx,dy in ((-.006,0),(.006,0),(0,-.006),(0,.006))]
        chosen=None
        for goal in goals:
            try:destination=self.worker.solve(goal.tolist())
            except ValueError:continue
            if self.clear_path(start,destination):chosen=[goal];break
            event['rejected_paths']+=1
            if not self.clear_configuration(destination):continue
            current=np.array(self.worker.tip())
            routes=[
                [current+[dx,dy,.004],goal+[dx,dy,.008],goal]
                for dx,dy in ((-.008,0),(.008,0),(0,-.008),(0,.008))]
            for route in routes:
                previous=start;clear=True
                for waypoint in route:
                    try:q=self.worker.solve(waypoint.tolist())
                    except ValueError:clear=False;break
                    if not self.clear_path(previous,q):clear=False;break
                    previous=q
                if clear:chosen=route;break
                event['rejected_paths']+=1
            if chosen:break
        if chosen is None:
            event['outcome']='no_clear_sampled_path';self.plans.append(event)
            self.stop('no_clear_working_path');return
        event['waypoints_m']=[x.tolist() for x in chosen]
        event['outcome']='planned';self.plans.append(event)
        for waypoint in chosen:
            super().worker_move(waypoint.tolist(),seconds if len(chosen)==1 else max(.15,seconds/len(chosen)))
            if self.supervisor.state!='RUNNING':break

    def run(self,auto_authorize=False):
        try:
            report=super().run(auto_authorize)
            report.update(planned_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                working_path_plans=self.plans,
                working_corridor_actions=self.corridor_actions,
                planning_note='31 motor-space samples per segment against frozen scene copies; live contact/force guards remain active, not a continuous collision guarantee.')
            return report
        finally:
            if self.planner is not None and p.isConnected(self.planner):p.disconnect(self.planner)
