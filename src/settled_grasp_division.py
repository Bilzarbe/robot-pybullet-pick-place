"""Establish regulated stationary grip before starting lateral traction."""
import hashlib
from pathlib import Path
from observed_division import ObservedDivision,Scenario,TissueConfig,ROOT


class SettledGraspDivision(ObservedDivision):
    def __init__(self,*args,**kwargs):
        self.grip_settling=[]
        super().__init__(*args,**kwargs)

    def move(self,point,seconds):
        if self.phase=='Traccionar' and not self.grip_settling:
            event={'step':self.steps,'normal_before_n':self.normal,'strain_before':self.strain}
            self.grip_settling.append(event)
            # The inherited closure settle precedes ever_grasped, and thus
            # precedes torque regulation. Let that loop stabilize at rest.
            self.advance(400)
            event.update(normal_after_n=self.normal,strain_after=self.strain,bilateral_after=self.bilateral)
            if self.supervisor.state!='RUNNING':return
        return super().move(point,seconds)

    def run(self,auto_authorize=False):
        r=super().run(auto_authorize)
        r.update(settled_grasp_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                 grip_settling=self.grip_settling,experimental_grasp_changes_enabled=True)
        return r
