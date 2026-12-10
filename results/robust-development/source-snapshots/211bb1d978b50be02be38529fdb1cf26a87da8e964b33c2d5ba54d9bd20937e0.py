"""Contact-lever-aware jaw effort on the synthetic phantom, not hardware control."""
import hashlib
from pathlib import Path
import numpy as np
import pybullet as p
from observed_division import ObservedDivision,Scenario,TissueConfig,ROOT


class LoadAwareDivision(ObservedDivision):
    def __init__(self,*args,**kwargs):
        self.jaw_load_samples=[]
        self.jaw_effort_ceiling=.0024
        super().__init__(*args,**kwargs)

    def read_metrics(self):
        # Preserve metrics/guards and stop accounting, replace only the effort
        # law so the historical loop does not overwrite the applied command.
        regulate=self.grip_regulation;self.grip_regulation=False
        try:contacts=super().read_metrics()
        finally:self.grip_regulation=regulate
        if self.supervisor.state!='RUNNING' or self.no_grip:return contacts
        if self.phase!='Cerrar mordazas' and not self.ever_grasped:return contacts
        if self.force>self.cfg.force_limit_n or self.normal>self.cfg.normal_force_limit_n or self.strain>self.cfg.strain_limit:return contacts
        levers=[]
        for joint in (6,7):
            hits=[c for c in contacts if c[3]==joint and c[9]>.0001]
            if not hits:continue
            state=p.getLinkState(self.robot,joint,computeForwardKinematics=True)
            origin=np.array(state[4]);axis=np.array(p.getMatrixFromQuaternion(state[5])).reshape(3,3)[:,2]
            weighted=sum(c[9]*abs(float(np.dot(np.cross(np.array(c[5])-origin,np.array(c[7])),axis))) for c in hits)
            lever=weighted/sum(c[9] for c in hits)
            levers.append(float(np.clip(lever,.0001,.0102)))
        if not levers:return contacts
        normal_per_jaw=.225 if len(levers)==2 else .12
        desired=float(np.clip(normal_per_jaw*min(levers),.00005,self.jaw_effort_ceiling))
        previous=self.grip_torque
        self.grip_torque=min(desired,previous+.000004)
        self.peak_grip_torque=max(self.peak_grip_torque,self.grip_torque)
        self.min_grip_torque=min(self.min_grip_torque,self.grip_torque)
        if self.steps%50==0:
            self.jaw_load_samples.append({'step':self.steps,'phase':self.phase,
                'effective_contact_levers_mm':[x*1000 for x in levers],
                'applied_torque_limit_nm':previous,'next_torque_limit_nm':self.grip_torque,
                'normal_sum_n':self.normal,'bilateral':self.bilateral})
        return contacts

    def run(self,auto_authorize=False):
        r=super().run(auto_authorize)
        r.update(load_aware_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            jaw_load_samples=self.jaw_load_samples,jaw_effort_ceiling_nm=self.jaw_effort_ceiling,
            experimental_grasp_changes_enabled=True,
            grip_effort_note='Native normal-contact moment arms; 0.225 N nominal per jaw, 0.12 N with one jaw contacting; 2.4 mNm ceiling, 4 mNm/s upward slew; unchanged force/strain alarms. Not hardware calibration.')
        return r
