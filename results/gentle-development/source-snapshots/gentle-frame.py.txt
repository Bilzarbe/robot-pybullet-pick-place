"""Short, observed exposure steps under unchanged contact and strain limits."""
import hashlib
import math
from pathlib import Path
import numpy as np
from port_exposure import PortExposure
from synthetic_appendix import ExposureScene


class GentleExposure(PortExposure):
    def move(self,point,seconds):
        if self.phase=='Aproximar':
            # The phantom and jaws rotate with scenario yaw. The inherited
            # approach offset had remained in world X instead of that frame.
            point=np.array(point,dtype=float);center=np.array(self.grasp_start)
            delta=point-center;angle=math.radians(self.scenario.yaw_deg)
            delta[:2]=np.array([[math.cos(angle),-math.sin(angle)],
                [math.sin(angle),math.cos(angle)]])@delta[:2]
            return super().move((center+delta).tolist(),seconds)
        if self.phase!='Traccionar':return super().move(point,seconds)
        for _ in range(64):
            if self.supervisor.state!='RUNNING':return
            observed=self.visibility()
            if observed>=self.cfg.visibility_goal:
                self.advance(300)
                recent=[s['visible_fraction'] for s in self.samples[-6:]]
                if self.supervisor.state!='RUNNING':return
                if len(recent)==6 and min(recent)>=self.cfg.visibility_goal:
                    self.perform_work();return
            action=self.choose_action()
            if action is None:self.stop('no_feasible_gentle_exposure');return
            start=np.array(self.tip());delta=np.array(action['delta_m'])*.25
            action.update(step=self.steps,visible_before=observed,delta_m=delta.tolist(),
                start_tip_m=start.tolist(),goal_tip_m=(start+delta).tolist())
            self.actions.append(action)
            ExposureScene.move(self,(start+delta).tolist(),.18)
            if self.supervisor.state=='RUNNING':self.advance(120)
            action.update(visible_after=self.visibility(),strain_after=self.strain)
        if self.supervisor.state=='RUNNING':self.stop('gentle_exposure_budget')

    def run(self,auto_authorize=False):
        r=super().run(auto_authorize)
        r['gentle_source_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        return r
