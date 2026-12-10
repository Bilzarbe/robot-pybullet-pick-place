"""Clear the support before lateral traction; preserve native grasp contacts."""
import hashlib
from pathlib import Path
import numpy as np
from robust_division import RobustDivision,Scenario,TissueConfig,ROOT
from synthetic_appendix import ExposureScene


class StableGraspDivision(RobustDivision):
    def __init__(self,*args,**kwargs):
        kwargs.setdefault('angular_contact_radius_m',.0008)
        self.clearance_lift_events=[]
        super().__init__(*args,**kwargs)

    def move(self,point,seconds):
        if self.phase=='Traccionar' and not self.clearance_lift_events:
            start=np.array(self.tip());goal=start+[0,0,.002]
            event={'step':self.steps,'start_tip_m':start.tolist(),'goal_tip_m':goal.tolist(),
                   'strain_before':self.strain,'bilateral_before':self.bilateral}
            self.clearance_lift_events.append(event)
            try:ExposureScene.move(self,goal.tolist(),.4)
            except ValueError:self.stop('kinematic_workspace_limit');return
            if self.supervisor.state=='RUNNING':self.advance(150)
            event.update(strain_after=self.strain,bilateral_after=self.bilateral)
            if self.supervisor.state!='RUNNING':return
        return super().move(point,seconds)

    def run(self,auto_authorize=False):
        r=super().run(auto_authorize)
        r.update(stable_grasp_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                 clearance_lift_events=self.clearance_lift_events)
        return r
