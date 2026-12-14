"""Connected exposure with physical access collars and port-constrained virtual view."""
import hashlib
from pathlib import Path
import numpy as np
import pybullet as p
from connected_anatomy import ConnectedAnatomy
from access_ports import AccessPort


class PortExposure(ConnectedAnatomy):
    def __init__(self,*args,port_offset_m=0.,**kwargs):
        self.access_ports=[];self.port_samples=[];self.port_offset_m=port_offset_m
        self.minimum_port_clearance=1.;self.peak_port_force=0.
        self.camera_entry=np.array([0.,-.02,.22])
        self.constrained_camera_events=[]
        self.camera_access_ready=False
        super().__init__(*args,**kwargs)

    def setup(self):
        super().setup()
        for robot in (self.robot,self.worker.robot):
            center=np.array(p.getLinkState(robot,13,computeForwardKinematics=True)[4])
            center[0]+=self.port_offset_m
            self.access_ports.append(AccessPort(center))
        self.camera_access_ready=self.reframe_virtual_camera()

    def reframe_virtual_camera(self):
        if not hasattr(self,'roi_center'):return False
        target=np.array(self.camera_target());direction=self.camera_entry-target
        direction/=max(float(np.linalg.norm(direction)),1e-9)
        old=self.eye[:];best=None
        # Camera access is geometric, not initial target exposure: the tissue
        # is deliberately hidden before retraction. Keep these tests separate.
        if abs(direction[2])<np.cos(np.deg2rad(20)):return False
        # Only insertion along the same entry-target ray; no free azimuth bank.
        for distance in (.06,.08,.04):
            self.eye=(target+direction*distance).tolist()
            score=self.tissue_exposure()+self.context_view()
            if best is None or score>best[0]:best=(score,self.eye[:])
        if best is not None:
            self.eye=best[1];self.camera_access_ready=True
            self.constrained_camera_events.append({'step':self.steps,'entry_m':self.camera_entry.tolist(),
                'eye_m':self.eye[:],'target_m':target.tolist(),'kind':'virtual optical ray through fixed entry; no ECM'})
            return True
        self.eye=old
        return False

    def read_metrics(self):
        contacts=super().read_metrics()
        if self.access_ports:
            if self.supervisor.state in ('RUNNING','PAUSED') and not self.camera_access_ready:
                self.stop('no_observable_camera_access')
            for robot,port in zip((self.robot,self.worker.robot),self.access_ports):
                state=p.getLinkState(robot,3,computeForwardKinematics=True)
                axis=np.array(p.getMatrixFromQuaternion(state[5])).reshape(3,3)[:,2]
                clearance=port.shaft_clearance(np.array(state[4]),axis)
                force=port.force_on(robot)
                self.minimum_port_clearance=min(self.minimum_port_clearance,clearance)
                self.peak_port_force=max(self.peak_port_force,force)
                if self.steps%50==0:self.port_samples.append({'step':self.steps,'robot':robot,
                    'clearance_mm':clearance*1000,'normal_force_n':force})
                if self.supervisor.state in ('RUNNING','PAUSED'):
                    if clearance<0:self.stop('shaft_outside_access_port')
                    elif force>.01:self.stop('access_port_contact_force')
        return contacts

    def run(self,auto_authorize=False):
        r=super().run(auto_authorize)
        r.update(port_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            port_geometry_sha256=hashlib.sha256((Path(__file__).parent/'access_ports.py').read_bytes()).hexdigest(),
            access_port_samples=self.port_samples,minimum_port_clearance_mm=self.minimum_port_clearance*1000,
            peak_access_port_normal_n=self.peak_port_force,constrained_camera_events=self.constrained_camera_events,
            camera_access_ready=self.camera_access_ready,
            port_centers_m=[x.center.tolist() for x in self.access_ports],port_bore_diameter_mm=12,
            access_scope='Two rigid segmented collars at native PSM RCMs; no full abdominal wall, valves or CO2; geometric virtual camera entry, no ECM')
        return r
