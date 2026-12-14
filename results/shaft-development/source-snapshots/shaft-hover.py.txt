"""Derived shaft collision geometry and bounded, remeasured grasp alignment."""
import hashlib,math
from pathlib import Path
from unittest.mock import patch
import numpy as np
import pybullet as p
from observed_grasp_workspace import ObservedGraspWorkspace
from synthetic_appendix import ExposureScene
ROOT=Path(__file__).resolve().parents[1]


class ShaftWorkspace(ObservedGraspWorkspace):
    def __init__(self,*args,**kwargs):
        self.actual_model_loads=[]
        super().__init__(*args,**kwargs)

    def setup(self):
        original=p.loadURDF
        def load(path,*args,**kwargs):
            if str(path).replace('\\','/').endswith('assets/dvrk_psm/psm.urdf'):
                path='assets/psm_shaft/psm.urdf';self.actual_model_loads.append(path)
            return original(path,*args,**kwargs)
        # The historical loader has no model parameter. Redirect only its exact
        # asset path during initialization; never reset bodies after permission.
        with patch.object(p,'loadURDF',side_effect=load):super().setup()

    def move(self,point,seconds):
        if self.phase!='Aproximar':return super().move(point,seconds)
        angle=math.radians(self.scenario.yaw_deg)
        def target():
            center,rotation=p.getBasePositionAndOrientation(self.grip_core)
            goal=np.array([center[0]-.001*math.cos(angle),center[1]-.001*math.sin(angle),max(.0024,center[2])])
            return center,rotation,goal,float(np.linalg.norm(goal-self.tip()))
        # Enter from above: direct diagonal approach had pushed the free core
        # ahead of an open finger rather than bringing it between the jaws.
        if not self.no_grip:self.jaw=.35
        hover=target()[2]+[0,0,.012]
        ExposureScene.move(self,hover.tolist(),.4)
        if self.supervisor.state=='RUNNING':self.advance(80)
        for attempt in range(10):
            if self.supervisor.state!='RUNNING':return
            center,rotation,goal,error=target()
            self.grasp_alignment.append({'step':self.steps,'core_m':list(center),'core_orientation':list(rotation),
                'target_m':goal.tolist(),'tip_error_mm':error*1000,'attempt':attempt})
            if attempt and error<.0006:return
            if attempt:
                delta=goal-self.tip();goal=np.array(self.tip())+delta*min(1.,.0006/max(error,1e-9))
            ExposureScene.move(self,goal.tolist(),seconds if attempt==0 else .15)
            if self.supervisor.state=='RUNNING':self.advance(30)
        if self.supervisor.state=='RUNNING' and target()[3]>.0015:self.stop('remeasured_alignment_budget')

    def run(self,auto_authorize=False):
        r=super().run(auto_authorize)
        r.update(shaft_workspace_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            actual_model_loads=self.actual_model_loads,
            shaft_urdf_sha256=hashlib.sha256((ROOT/'assets/psm_shaft/psm.urdf').read_bytes()).hexdigest(),
            shaft_model_note='Additional collision cylinder on the real roll link; original mass/inertia/joint limits retained, not calibrated hardware.')
        return r
