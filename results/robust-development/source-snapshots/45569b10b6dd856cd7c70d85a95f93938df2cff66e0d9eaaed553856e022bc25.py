"""Center the native jaw closing plane on the observed core; no attachments."""
import hashlib,math
from pathlib import Path
import numpy as np
import pybullet as p
from robust_division import RobustDivision,Scenario,TissueConfig,ROOT


class StableGraspDivision(RobustDivision):
    def __init__(self,*args,**kwargs):
        kwargs.setdefault('angular_contact_radius_m',.0008)
        self.grasp_pose_events=[]
        super().__init__(*args,**kwargs)

    def move(self,point,seconds):
        if self.phase=='Aproximar':
            center=np.array(p.getBasePositionAndOrientation(self.grip_core)[0])
            point=center.copy();point[2]=max(.0012,center[2]-.0012)
            self.grasp_pose_events.append({'step':self.steps,'tip_target_m':point.tolist(),
                'core_center_m':center.tolist(),'orientation_xyzw':self.orientation,
                'kind':'core centered in jaw closing plane; remove legacy world-x offset'})
            point=point.tolist()
        return super().move(point,seconds)

    def run(self,auto_authorize=False):
        r=super().run(auto_authorize)
        r.update(stable_grasp_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                 grasp_pose_events=self.grasp_pose_events)
        return r
