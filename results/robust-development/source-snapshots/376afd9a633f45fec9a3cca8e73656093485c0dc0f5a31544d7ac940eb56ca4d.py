"""Measured exposure and local division on an uncalibrated synthetic phantom."""
import hashlib,math
from pathlib import Path
import numpy as np
import pybullet as p
from tracking_division import TrackingDivision,Scenario,TissueConfig,ROOT
from synthetic_appendix import ExposureScene


class RobustDivision(TrackingDivision):
    def __init__(self,*args,optical_enclosure=False,**kwargs):
        self.optical_enclosure=None;self.use_optical_enclosure=optical_enclosure
        self.replan_wait_events=[]
        self.load_relief_events=[]
        kwargs.setdefault('angular_contact_radius_m',.0012)
        super().__init__(*args,**kwargs)

    def reframe_virtual_camera(self):
        if not self.division_stage:return super().reframe_virtual_camera()
        if self.occlude_site and self.use_optical_enclosure and self.optical_enclosure is None:
            shape=p.createCollisionShape(p.GEOM_SPHERE,radius=.02)
            visual=p.createVisualShape(p.GEOM_SPHERE,radius=.02,rgbaColor=[.12,.12,.12,1])
            self.optical_enclosure=p.createMultiBody(0,shape,visual,self.cut_target_center().tolist())
            for body in self.nodes+[self.grip_core,self.pad,self.robot,self.worker.robot,self.protected,self.floor]:
                for link in range(-1,p.getNumJoints(body)):p.setCollisionFilterPair(self.optical_enclosure,body,-1,link,0)
        previous=self.eye[:];target=np.array(self.camera_target());candidates=[]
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
            'kind':'expanded virtual section observation; no ECM or endoscope path validation'})
        return True

    def choose_action(self):
        xyz=np.array(self.positions);centers=xyz.reshape(self.cfg.rings,self.cfg.sectors,3).mean(axis=1)
        nearest=int(np.argmin(np.linalg.norm(centers[:,:2]-np.array(self.roi_center)[:2],axis=1)))
        tangent=centers[min(self.cfg.rings-1,nearest+1)]-centers[max(0,nearest-1)];tangent[2]=0
        if np.linalg.norm(tangent)<1e-8:return None
        tangent/=np.linalg.norm(tangent);normal=np.array([-tangent[1],tangent[0],0.])
        influence=np.repeat(np.linspace(0,1,self.cfg.rings),self.cfg.sectors)[:,None]
        tip=np.array(self.tip());lower,upper=map(np.array,p.getAABB(self.protected));candidates=[]
        for direction in (normal,-normal):
            look=direction*.010+np.array([0,0,.006])
            # Keep the original obstacle look-ahead: a short clear step can
            # otherwise lead into a dead end beside the protected region.
            if any(np.all(x>=lower-.003) and np.all(x<=upper+.003) for x in (tip+t*look for t in np.linspace(0,1,11))):continue
            visible=self.predicted_visibility((xyz+influence*look).tolist())
            for lateral,height in ((.002,.0015),(.001,.00075),(.0004,0)):
                delta=direction*lateral+np.array([0,0,height])
                predicted=xyz+influence*delta
                strain=max(0.,max(np.linalg.norm(predicted[a]-predicted[b])/rest-1 for (a,b),rest in self.reference_lengths.items()))
                if strain>.62:continue
                if any(np.all(x>=lower-.003) and np.all(x<=upper+.003) for x in (tip+t*delta for t in np.linspace(0,1,11))):continue
                endpoint=tip+delta;clearance=np.linalg.norm(np.maximum(lower-endpoint,np.maximum(endpoint-upper,0)))
                # Retain geometry-based choice; predict the action actually
                # requested instead of rejecting on a fixed 10 mm extrapolation.
                score=100*visible-2*strain+clearance+100*lateral
                candidates.append((score,delta,visible,strain))
        if not candidates:return None
        _,delta,visible,strain=max(candidates,key=lambda x:x[0])
        return {'delta_m':delta.tolist(),'predicted_visible_fraction':visible,'predicted_axial_strain':strain}

    def choose_wrist(self,targets):
        if super().choose_wrist(targets):return True
        original=self.worker.orientation
        for axis in (0,1,2):
            for angle in (-60,-40,40,60):
                euler=[0.,0.,0.];euler[axis]=math.radians(angle)
                orientation=p.multiplyTransforms([0,0,0],p.getQuaternionFromEuler(euler),
                    [0,0,0],self.reference_worker_orientation)[1]
                self.worker.orientation=orientation
                try:feasible=all(self.clear_configuration(self.worker.solve(list(point))) for point in targets)
                except ValueError:feasible=False
                if feasible:
                    self.wrist_selections.append({'step':self.steps,'old_orientation_xyzw':original,
                        'selected_orientation_xyzw':orientation,'targets_m':[list(x) for x in targets],
                        'kind':'expanded wrist bank with unchanged collision margins'})
                    return True
        self.worker.orientation=original;return False

    def find_route(self,start,point):
        route=super().find_route(start,point)
        for attempt in range(2):
            if route or self.supervisor.state!='RUNNING':break
            self.replan_wait_events.append({'step':self.steps,'requested_tip_m':list(point),'attempt':attempt+1})
            self.advance(100)
            if self.supervisor.state!='RUNNING':break
            self.planner_snapshot();route=super().find_route(self.worker.arm[:],point)
        return route

    def relieve_load(self):
        for _ in range(6):
            if self.supervisor.state!='RUNNING' or self.strain<=.5:return
            tip=np.array(self.tip());direction=np.array(self.grasp_start)-tip
            direction*=min(1.,.0004/max(np.linalg.norm(direction),1e-9))
            goal=tip+direction;goal[2]=max(.002,goal[2])
            event={'step':self.steps,'strain_before':self.strain,'goal_tip_m':goal.tolist()}
            self.load_relief_events.append(event)
            try:ExposureScene.move(self,goal.tolist(),.15)
            except ValueError:self.stop('kinematic_workspace_limit');return
            if self.supervisor.state=='RUNNING':self.advance(150)
            event['strain_after']=self.strain

    def move(self,point,seconds):
        if self.phase!='Traccionar':return super().move(point,seconds)
        for index in range(32):
            if self.supervisor.state!='RUNNING':return
            if index>=2 and self.visibility()<self.cfg.visibility_goal:self.reframe_virtual_camera()
            observed=self.visibility()
            accessible=False
            if observed>=self.cfg.visibility_goal:
                center=np.array(p.getBasePositionAndOrientation(self.pad)[0])
                accessible=self.choose_wrist([(center+[dx,0,.0004]).tolist() for dx in (-.0007,.0007)])
            if accessible:
                self.advance(350)
                recent=[s['visible_fraction'] for s in self.samples[-6:]]
                if self.supervisor.state!='RUNNING':return
                if len(recent)==6 and min(recent)>=self.cfg.visibility_goal:
                    self.relieve_load()
                    if self.supervisor.state!='RUNNING':return
                    if self.visibility()<self.cfg.visibility_goal:self.reframe_virtual_camera()
                    if self.visibility()<self.cfg.visibility_goal:continue
                    self.perform_work();return
            action=self.choose_action()
            if action is None:self.stop('no_feasible_exposure_action');return
            start=np.array(self.tip());goal=start+action['delta_m']
            action.update(step=self.steps,visible_before=observed,start_tip_m=start.tolist(),goal_tip_m=goal.tolist())
            self.actions.append(action)
            try:ExposureScene.move(self,goal.tolist(),.4)
            except ValueError:self.stop('kinematic_workspace_limit');return
            if self.supervisor.state=='RUNNING':self.advance(120)
            action.update(visible_after=self.visibility(),strain_after=self.strain,traction_after_n=self.force)
        if self.supervisor.state=='RUNNING':self.stop('exposure_action_budget')

    def run(self,auto_authorize=False):
        r=super().run(auto_authorize)
        r.update(robust_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                 exposure_action_count=len(self.actions),optical_enclosure_control=self.use_optical_enclosure,
                 replan_wait_events=self.replan_wait_events,load_relief_events=self.load_relief_events,
                 controller='short-action geometric exposure and local division using simulator state')
        return r
