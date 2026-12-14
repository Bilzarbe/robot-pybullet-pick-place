"""Observe the moving grip core before closure; simulator-state research only."""
import hashlib,math
from pathlib import Path
import numpy as np
import pybullet as p
from workspace_exposure import WorkspaceExposure
from synthetic_appendix import ExposureScene
from access_refinement import ClearanceLeaflet,SmoothScope


class ObservedGraspWorkspace(WorkspaceExposure):
    def __init__(self,*args,**kwargs):
        self.grasp_alignment=[];self.peak_scope_tissue_force=0.
        super().__init__(*args,**kwargs)

    def setup(self):
        super().setup()
        # Component replacement is initialization, before authorization.
        for valve in self.valves:p.removeBody(valve.body)
        p.removeBody(self.scope.body)
        entries=[port.center for port in self.access_ports]+[self.camera_entry]
        self.valves=[ClearanceLeaflet(e,initial_open=True) for e in entries]
        self.scope=SmoothScope(self.camera_entry,self.eye)

    def move(self,point,seconds):
        if self.phase!='Aproximar':return super().move(point,seconds)
        angle=math.radians(self.scenario.yaw_deg)
        for attempt in range(4):
            if self.supervisor.state!='RUNNING':return
            center,rotation=p.getBasePositionAndOrientation(self.grip_core)
            target=[center[0]-.001*math.cos(angle),center[1]-.001*math.sin(angle),max(.0024,center[2]-.0006)]
            error=float(np.linalg.norm(np.array(self.tip())-target))
            self.grasp_alignment.append({'step':self.steps,'core_m':list(center),'core_orientation':list(rotation),
                'target_m':list(target),'tip_error_mm':error*1000})
            if attempt and error<.0006:return
            if attempt:
                delta=np.array(target)-self.tip();target=(np.array(self.tip())+delta*min(1.,.0003/max(error,1e-9))).tolist()
            ExposureScene.move(self,list(target),seconds if attempt==0 else .15)
            if self.supervisor.state=='RUNNING':self.advance(30)
        if self.supervisor.state=='RUNNING' and error>.0015:self.stop('observed_grasp_alignment_budget')

    def read_metrics(self):
        if self.scope is not None:
            tissue=self.node_set|{self.grip_core}|set(self.ribbon_nodes)
            force=sum(c[9] for c in p.getContactPoints(bodyA=self.scope.body) if c[2] in tissue)
            self.peak_scope_tissue_force=max(self.peak_scope_tissue_force,force)
            if self.supervisor.state in ('RUNNING','PAUSED') and force>.002:
                self.stop('camera_tissue_contact')
        return super().read_metrics()

    def run(self,auto_authorize=False):
        r=super().run(auto_authorize)
        r.update(observed_grasp_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            access_refinement_sha256=hashlib.sha256((Path(__file__).parent/'access_refinement.py').read_bytes()).hexdigest(),
            observed_grasp_alignment=self.grasp_alignment,peak_scope_tissue_normal_n=self.peak_scope_tissue_force)
        return r
