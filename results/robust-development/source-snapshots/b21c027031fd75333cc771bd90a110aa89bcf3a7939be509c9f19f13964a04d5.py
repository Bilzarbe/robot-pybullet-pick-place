"""Oblique grasp places the core deeper between native PSM jaws; no attachments."""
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
            yaw=p.getQuaternionFromEuler([0,0,math.radians(self.scenario.yaw_deg)])
            inverse=p.invertTransform([0,0,0],yaw)[1]
            tilt=p.getQuaternionFromEuler([0,math.radians(55),0])
            rotation=p.multiplyTransforms([0,0,0],yaw,[0,0,0],tilt)[1]
            rotation=p.multiplyTransforms([0,0,0],rotation,[0,0,0],inverse)[1]
            self.orientation=p.multiplyTransforms([0,0,0],rotation,[0,0,0],self.orientation)[1]
            self.orientation=p.multiplyTransforms([0,0,0],self.orientation,[0,0,0],
                p.getQuaternionFromEuler([0,0,math.pi/2]))[1]
            self.jaw=math.radians(35)/2
            forward=np.array(p.getMatrixFromQuaternion(self.orientation)).reshape(3,3)[:,2]
            center=np.array(p.getBasePositionAndOrientation(self.grip_core)[0])
            point=center+forward*.0025;point[2]=max(.0013,point[2])
            self.grasp_pose_events.append({'step':self.steps,'tip_target_m':point.tolist(),
                'core_center_m':center.tolist(),'orientation_xyzw':self.orientation,'jaw_depth_target_mm':2.5})
            point=point.tolist()
            # Clock the open jaws horizontally and rotate at a high waypoint,
            # then descend; do not sweep an open jaw through the floor.
            super().move((np.array(point)+[0,0,.012]).tolist(),.5)
            if self.supervisor.state!='RUNNING':return
        return super().move(point,seconds)

    def run(self,auto_authorize=False):
        r=super().run(auto_authorize)
        r.update(stable_grasp_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                 grasp_pose_events=self.grasp_pose_events)
        return r
