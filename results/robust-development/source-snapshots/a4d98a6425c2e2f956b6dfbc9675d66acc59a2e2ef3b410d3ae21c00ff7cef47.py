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
        self.tactile_jaw=None
        self.aperture_samples=[]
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

    def advance(self,count,monitor=True):
        for _ in range(count):
            if self.supervisor.state=='RUNNING' and not self.no_grip and (self.phase=='Cerrar mordazas' or self.ever_grasped):
                contacts=[c for c in p.getContactPoints(self.robot,self.grip_core) if c[9]>0]
                normal=sum(c[9] for c in contacts);links={c[3] for c in contacts}
                if self.tactile_jaw is None and normal>.02:
                    self.tactile_jaw=sum(abs(p.getJointState(self.robot,j)[0]) for j in (6,7))/2
                if self.tactile_jaw is not None:
                    target=.3 if {6,7}<=links else .06
                    self.tactile_jaw=float(np.clip(self.tactile_jaw+np.clip((normal-target)*.0005,-.0002,.0002),0,math.radians(65)/2))
                    self.jaw=self.tactile_jaw
                    if self.steps%50==0:self.aperture_samples.append({'step':self.steps,'core_normal_sum_n':normal,
                        'core_bilateral':{6,7}<=links,'jaw_target_rad':self.jaw})
            super().advance(1,monitor)

    def run(self,auto_authorize=False):
        r=super().run(auto_authorize)
        r.update(stable_grasp_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                 grasp_pose_events=self.grasp_pose_events,aperture_samples=self.aperture_samples,
                 aperture_force_target_n=.3)
        return r
