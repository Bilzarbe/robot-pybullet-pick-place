"""Short-action, load-aware exposure for the synthetic two-PSM benchmark.

Uses simulator state, not clinical perception or calibrated tissue mechanics.
Historical controllers are unchanged.
"""
import hashlib,math
from pathlib import Path
import numpy as np
import pybullet as p
from tracking_division import TrackingDivision,Scenario,TissueConfig,ROOT
from synthetic_appendix import ExposureScene


class RobustDivision(TrackingDivision):
    def __init__(self,*args,**kwargs):
        self.robust_actions=[]
        self.effort_previous=.001
        super().__init__(*args,**kwargs)

    def read_metrics(self):
        contacts=super().read_metrics()
        # Regulate closure as well as prolonged grasp. Never change effort in
        # PAUSED/STOPPED; inherited guards still see every physical sample.
        if self.supervisor.state=='RUNNING' and not self.no_grip:
            if self.phase=='Cerrar mordazas' or self.ever_grasped:
                desired=float(np.clip(.001+.002*(.35-self.normal),.00015,.0016))
                self.grip_torque=float(np.clip(desired,self.effort_previous-.000002,
                                               self.effort_previous+.000002))
                self.effort_previous=self.grip_torque
                self.peak_grip_torque=max(self.peak_grip_torque,self.grip_torque)
                self.min_grip_torque=min(self.min_grip_torque,self.grip_torque)
        return contacts

    def reframe_virtual_camera(self):
        previous=self.eye[:];target=np.array(self.camera_target() if self.division_stage else self.roi_center)
        candidates=[]
        for radius,height in ((.03,.15),(.05,.09),(.06,.12),(.04,.045),(.06,.025),(.08,.06)):
            for angle in np.linspace(0,2*math.pi,16,endpoint=False):
                self.eye=[target[0]+radius*math.cos(angle),target[1]+radius*math.sin(angle),height]
                exposure,context=self.tissue_exposure(),self.context_view()
                if exposure>=self.cfg.visibility_goal and context>=.5:
                    score=2*min(exposure,context)+.1*(exposure+context)-.3*np.linalg.norm(np.array(self.eye)-previous)
                    candidates.append((score,self.eye[:]))
        self.eye=previous
        if not candidates:return False
        self.eye=max(candidates,key=lambda x:x[0])[1]
        self.camera_events.append({'step':self.steps,'old_eye_m':previous,'new_eye_m':self.eye[:],
            'kind':'expanded virtual observation bank; no ECM or endoscope path validation'})
        return True

    def choose_short_action(self):
        xyz=np.array(self.positions);centers=xyz.reshape(self.cfg.rings,self.cfg.sectors,3).mean(axis=1)
        tangent=centers[-1]-centers[0];tangent[2]=0;tangent/=max(np.linalg.norm(tangent),1e-9)
        normal=np.array([-tangent[1],tangent[0],0.])
        tip=np.array(self.tip());lower,upper=map(np.array,p.getAABB(self.protected))
        influence=np.repeat(np.linspace(0,1,self.cfg.rings),self.cfg.sectors)[:,None]
        candidates=[]
        away=np.array(self.roi_center)-np.array(self.protected_center)
        preferred=1 if np.dot(normal,away)>=0 else -1
        for sign in (preferred,):
            for lateral,height in ((.00075,.00045),(.0005,0),(.00025,.0002)):
                delta=sign*normal*lateral+np.array([0,0,height])
                predicted=xyz+influence*delta
                strain=max(0.,max(np.linalg.norm(predicted[a]-predicted[b])/rest-1 for (a,b),rest in self.reference_lengths.items()))
                if strain>.52:continue
                if any(np.all(x>=lower-.003) and np.all(x<=upper+.003) for x in (tip,tip+delta)):continue
                visible=self.predicted_visibility(predicted.tolist())
                score=100*visible-8*strain+10000*np.linalg.norm((tip+delta-np.array(self.roi_center))[:2])
                candidates.append((score,delta,visible,strain))
        if not candidates:return None
        _,delta,visible,strain=max(candidates,key=lambda x:x[0])
        return {'delta_m':delta.tolist(),'predicted_visible_fraction':visible,'predicted_axial_strain':strain}

    def move(self,point,seconds):
        if self.phase=='Aproximar':
            center=np.array(p.getBasePositionAndOrientation(self.grip_core)[0])
            yaw=math.radians(self.scenario.yaw_deg)
            point=(center+[-.001*math.cos(yaw),-.001*math.sin(yaw),-.0012]).tolist()
            point[2]=max(.0012,point[2])
        if self.phase!='Traccionar':return super().move(point,seconds)
        # Retract in small measured actions; do not demand 100% floor visibility
        # when the existing task criterion is 80%. Settle before work begins.
        start_tip=np.array(self.tip())
        for index in range(32):
            if self.supervisor.state!='RUNNING':return
            observed=self.visibility()
            displaced=np.linalg.norm((np.array(self.tip())-start_tip)[:2])>=.006
            if displaced and (observed<.8 or self.strain>.4):self.reframe_virtual_camera()
            accessible=False
            if displaced and self.visibility()>=.8:
                center=np.array(p.getBasePositionAndOrientation(self.pad)[0])
                accessible=self.choose_wrist([(center+[dx,0,.0004]).tolist() for dx in (-.0007,.0007)])
            if accessible:
                self.advance(350)
                recent=[s['visible_fraction'] for s in self.samples[-6:]]
                if self.supervisor.state!='RUNNING':return
                if len(recent)==6 and min(recent)>=.8 and self.bilateral:
                    self.perform_work();return
            action=self.choose_short_action()
            if action is None:self.stop('no_feasible_exposure_action');return
            start=np.array(self.tip());goal=start+action['delta_m']
            action.update(step=self.steps,visible_before=self.visibility(),start_tip_m=start.tolist(),goal_tip_m=goal.tolist())
            self.actions.append(action);self.robust_actions.append(action)
            try:ExposureScene.move(self,goal.tolist(),.25)
            except ValueError:self.stop('kinematic_workspace_limit');return
            if self.supervisor.state=='RUNNING':self.advance(120)
            action.update(visible_after=self.visibility(),strain_after=self.strain,traction_after_n=self.force)
        if self.supervisor.state=='RUNNING':self.stop('exposure_action_budget')

    def run(self,auto_authorize=False):
        r=super().run(auto_authorize)
        r.update(robust_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                 exposure_action_count=len(self.robust_actions),grip_compression_target_n=.35,
                 grip_effort_slew_nm_per_s=.002,controller='short-action load-aware exposure and local division, simulator state')
        return r
