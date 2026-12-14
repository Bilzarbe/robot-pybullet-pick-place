"""Experimental coupled synthetic ribbon, not calibrated mesoappendix tissue."""
import hashlib,math
from pathlib import Path
import numpy as np
import pybullet as p
from contact_stable_division import ContactStableDivision
from bimanual_exposure import BimanualExposure


class ConnectedAnatomy(ContactStableDivision):
    def __init__(self,*args,ribbon_stiffness=.15,**kwargs):
        self.ribbon_links=[];self.ribbon_nodes=[];self.ribbon_peak_force=0.
        self.ribbon_stiffness=ribbon_stiffness
        self.connected_hold_visibility=[]
        super().__init__(*args,**kwargs)

    def move(self,point,seconds):
        # Exposure-only task does not require access to the historical separate
        # work patch. Do not keep pulling visible tissue to prepare that task.
        if self.phase=='Traccionar':return BimanualExposure.move(self,point,seconds)
        return super().move(point,seconds)

    def setup(self):
        super().setup()
        theta=math.radians(self.scenario.yaw_deg)
        lateral=np.array([-math.sin(theta),math.cos(theta),0.])
        for ring in range(1,self.cfg.rings-1):
            tissue=self.nodes[ring*self.cfg.sectors]
            start=np.array(p.getBasePositionAndOrientation(tissue)[0])
            shape=p.createCollisionShape(p.GEOM_SPHERE,radius=.0004)
            visual=p.createVisualShape(p.GEOM_SPHERE,radius=.0004,rgbaColor=[.9,.65,.25,1])
            mid=p.createMultiBody(.00001,shape,visual,start+lateral*.002)
            anchor=p.createMultiBody(0,shape,visual,start+lateral*.004)
            self.ribbon_nodes.extend([mid,anchor])
            for a,b in ((tissue,mid),(mid,anchor)):
                rest=np.linalg.norm(np.array(p.getBasePositionAndOrientation(b)[0])-p.getBasePositionAndOrientation(a)[0])
                self.ribbon_links.append((a,b,float(rest)))
            if ring>1:
                prev=self.ribbon_nodes[-4]
                rest=np.linalg.norm(np.array(p.getBasePositionAndOrientation(mid)[0])-p.getBasePositionAndOrientation(prev)[0])
                self.ribbon_links.append((prev,mid,float(rest)))
        # Internal contact proxies overlap with the attached surface; elastic
        # links carry their load. Robot contact remains enabled and monitored.
        for a in self.ribbon_nodes:
            for b in self.nodes+[self.grip_core]+self.ribbon_nodes:
                if a!=b:p.setCollisionFilterPair(a,b,-1,-1,0)

    def springs(self):
        super().springs()
        for a,b,rest in self.ribbon_links:
            x=np.array(p.getBasePositionAndOrientation(a)[0]);y=np.array(p.getBasePositionAndOrientation(b)[0])
            d=y-x;length=float(np.linalg.norm(d))
            va=np.array(p.getBaseVelocity(a)[0]);vb=np.array(p.getBaseVelocity(b)[0])
            direction=d/max(length,1e-12)
            force=(self.ribbon_stiffness*(length-rest)+.0001*np.dot(vb-va,direction))*direction
            self.ribbon_peak_force=max(self.ribbon_peak_force,float(np.linalg.norm(force)))
            p.applyExternalForce(a,-1,force.tolist(),x.tolist(),p.WORLD_FRAME)
            p.applyExternalForce(b,-1,(-force).tolist(),y.tolist(),p.WORLD_FRAME)

    def read_metrics(self):
        contacts=super().read_metrics()
        if self.supervisor.state in ('RUNNING','PAUSED') and self.stop_at is not None and self.steps*.001>=self.stop_at:
            self.stop('scripted_connected_operator_stop')
        if self.supervisor.state in ('RUNNING','PAUSED'):
            for robot in (self.robot,self.worker.robot if self.worker else self.robot):
                if any(c[9]>.005 and c[2] in self.ribbon_nodes for c in p.getContactPoints(bodyA=robot)):
                    self.stop('unplanned_ribbon_contact')
        return contacts

    def perform_work(self):
        # Exposure-only experiment: no division, no vascular or closure claims.
        self.phase='Mantener exposicion de anatomia conectada'
        for _ in range(10):
            if self.supervisor.state!='RUNNING':break
            self.advance(50)
            self.connected_hold_visibility.append(self.tissue_exposure())

    def run(self,auto_authorize=False):
        r=super().run(auto_authorize)
        r['isolated_division_success']=r['success']
        r['success']=False
        r['exposure_success']=bool(r['state']=='COMPLETED' and self.bilateral
            and len(self.connected_hold_visibility)==10 and min(self.connected_hold_visibility)>=.8
            and self.peak_force<=self.cfg.force_limit_n and self.peak_normal<=self.cfg.normal_force_limit_n
            and self.peak_strain<=self.cfg.strain_limit and self.peak_core_penetration<=.0004)
        r.update(connected_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            ribbon_spring_count=len(self.ribbon_links),ribbon_peak_spring_force_n=self.ribbon_peak_force,
            ribbon_stiffness_n_per_m=self.ribbon_stiffness,
            connected_hold_exposure=self.connected_hold_visibility,
            anatomical_scope='Coupled spring ribbon with fixed anchors; no vessels, lumen, closure, bag or validated anatomy')
        return r
