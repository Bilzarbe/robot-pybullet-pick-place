"""Integrated rigid cavity, passive valve surrogates and physical motorized camera."""
import hashlib
from pathlib import Path
import numpy as np
import pybullet as p
from gentle_exposure import GentleExposure
from workspace_mechanics import RigidCavity,LeafletValve,MechanicalScope
from access_ports import AccessPort


class WorkspaceExposure(GentleExposure):
    def __init__(self,*args,**kwargs):
        self.cavity=None;self.valves=[];self.scope=None;self.camera_port=None
        self.workspace_samples=[];self.scope_stop_commands=None;self.scope_stopped_delta=0.
        self.peak_wall_force=0.;self.peak_valve_force=0.
        super().__init__(*args,**kwargs)

    def setup(self):
        super().setup()
        entries=[port.center for port in self.access_ports]+[self.camera_entry]
        self.cavity=RigidCavity(entries)
        self.valves=[LeafletValve(e,initial_open=True) for e in entries]
        self.camera_port=AccessPort(self.camera_entry)
        self.scope=MechanicalScope(self.camera_entry,self.eye)
        self.camera_access_ready=True

    def camera_target(self):
        if self.scope is None:return super().camera_target()
        return (np.array(self.scope.eye())+self.scope.forward()*.06).tolist()

    def reframe_virtual_camera(self):
        if self.scope is None:return super().reframe_virtual_camera()
        if self.supervisor.state!='RUNNING':return False
        target=np.array(self.roi_center)+[0,0,.004]
        direction=self.camera_entry-target;direction/=np.linalg.norm(direction)
        try:return self.scope.request(target+direction*.06)
        except ValueError:return False

    def springs(self):
        super().springs()
        for valve in self.valves:valve.drive()
        if self.scope is not None:self.scope.drive()

    def stop(self,reason):
        super().stop(reason)
        if self.scope is not None:
            if self.scope_stop_commands is None:self.scope_stop_commands=self.scope.commands[:]
            self.scope.stop()

    def read_metrics(self):
        if self.scope is not None:self.eye=self.scope.eye()
        contacts=super().read_metrics()
        if self.scope is not None:
            bodies=(self.robot,self.worker.robot,self.scope.body)
            wall=sum(c[9] for body in bodies for panel in self.cavity.bodies for c in p.getContactPoints(body,panel))
            valve_force=sum(c[9] for body in bodies for valve in self.valves for c in p.getContactPoints(body,valve.body))
            self.peak_wall_force=max(self.peak_wall_force,wall);self.peak_valve_force=max(self.peak_valve_force,valve_force)
            clearance=self.camera_port.shaft_clearance(np.array(self.scope.eye()),self.scope.forward())
            if self.supervisor.state in ('RUNNING','PAUSED'):
                if wall>.01:self.stop('workspace_wall_contact')
                elif valve_force>.01:self.stop('valve_contact_force')
                elif clearance<0:self.stop('camera_port_clearance')
                elif any(c[9]>.002 for body in (self.robot,self.worker.robot) for c in p.getContactPoints(body,self.scope.body)):
                    self.stop('camera_instrument_contact')
            if self.scope_stop_commands is not None:
                self.scope_stopped_delta=max(self.scope_stopped_delta,max(abs(a-b) for a,b in zip(self.scope.commands,self.scope_stop_commands)))
            if self.steps%50==0:self.workspace_samples.append({'step':self.steps,'eye_m':self.eye[:],
                'forward':self.scope.forward().tolist(),'scope_commands':self.scope.commands[:],
                'wall_normal_n':wall,'valve_normal_n':valve_force,'camera_clearance_mm':clearance*1000,
                'valve_angles_rad':[v.angles() for v in self.valves]})
        return contacts

    def run(self,auto_authorize=False):
        r=super().run(auto_authorize)
        r.update(workspace_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            mechanics_source_sha256=hashlib.sha256((Path(__file__).parent/'workspace_mechanics.py').read_bytes()).hexdigest(),
            workspace_samples=self.workspace_samples,scope_max_stopped_command_delta=self.scope_stopped_delta,
            peak_wall_normal_n=self.peak_wall_force,peak_valve_normal_n=self.peak_valve_force,
            workspace_scope='Rigid box cavity, three passive leaflet surrogates and motorized three-axis scope; not anatomical abdomen, validated gas seal or dVRK ECM model')
        return r
