"""Load-regulated retractor for prolonged two-PSM synthetic work."""
import hashlib
from pathlib import Path
import time

import numpy as np
import pybullet as p
from bimanual_exposure import BimanualExposure,Scenario,TissueConfig,ROOT
from synthetic_appendix import DT,norm,sub


class CoordinatedExposure(BimanualExposure):
    def __init__(self,*args,grip_regulation=True,extra_hold_s=.8,angular_contact_radius_m=.0008,**kwargs):
        self.grip_regulation=grip_regulation
        self.extra_hold_s=extra_hold_s
        self.angular_contact_radius_m=angular_contact_radius_m
        self.grip_torque=.001
        self.grip_integral=0.
        self.grip_reference=None
        self.peak_grip_slip=0.
        self.peak_grip_torque=.001
        self.min_grip_torque=.001
        self.stop_grip_torque=None
        self.stop_grip_torque_delta=0.
        self.grip_samples=[]
        super().__init__(*args,**kwargs)

    def setup(self):
        super().setup()
        # A finite jaw patch can resist torque; point-contact rolling friction
        # underestimated this under the long tube's moment. Length scale stays
        # below the 2 mm core half-width and is fixed before authorization.
        for link in (6,7):p.changeDynamics(self.robot,link,
            rollingFriction=self.angular_contact_radius_m,spinningFriction=self.angular_contact_radius_m)
        p.changeDynamics(self.grip_core,-1,rollingFriction=self.angular_contact_radius_m,
                         spinningFriction=self.angular_contact_radius_m)

    def read_metrics(self):
        contacts=super().read_metrics()
        if self.ever_grasped:
            tip_state=p.getLinkState(self.robot,8,computeForwardKinematics=True)
            inverse=p.invertTransform(tip_state[4],tip_state[5])
            core=p.getBasePositionAndOrientation(self.grip_core)
            relative=p.multiplyTransforms(*inverse,*core)[0]
            if self.grip_reference is None: self.grip_reference=relative
            slip=norm(sub(relative,self.grip_reference))
            self.peak_grip_slip=max(self.peak_grip_slip,slip)
            if self.grip_regulation and self.supervisor.state=='RUNNING':
                # Bound motor effort and regulate measured compression. These
                # are phantom engineering settings, not clinical force limits.
                error=.45-self.normal
                self.grip_integral=float(np.clip(self.grip_integral+error*DT,-.15,.15))
                self.grip_torque=float(np.clip(.001+.002*error+.001*self.grip_integral,.0008,.0016))
                self.peak_grip_torque=max(self.peak_grip_torque,self.grip_torque)
                self.min_grip_torque=min(self.min_grip_torque,self.grip_torque)
            if self.steps%50==0:
                self.grip_samples.append({'step':self.steps,'normal_sum_n':self.normal,
                    'torque_limit_nm':self.grip_torque,'relative_grip_slip_mm':slip*1000,
                    'bilateral':self.bilateral,'state':self.supervisor.state})
        if self.supervisor.state=='STOPPED':
            if self.stop_grip_torque is None:self.stop_grip_torque=self.grip_torque
            self.stop_grip_torque_delta=max(self.stop_grip_torque_delta,abs(self.grip_torque-self.stop_grip_torque))
        return contacts

    def advance(self,count,monitor=True):
        # Same integration/guard order as ExposureScene.advance, with the jaw
        # effort exposed as a bounded feedback variable. No pose resets.
        for _ in range(count):
            started=time.perf_counter()
            self.poll_operator(); self.springs()
            p.setJointMotorControlArray(self.robot,self.joints,p.POSITION_CONTROL,
                targetPositions=self.joint_targets(),forces=[100,100,100,2,2,2,self.grip_torque,self.grip_torque,100,100,100,100],
                positionGains=[.2]*len(self.joints),velocityGains=[1]*len(self.joints))
            p.stepSimulation(); self.steps+=1
            if monitor:
                self.read_metrics()
                self.peak_force=max(self.peak_force,self.force)
                self.peak_normal=max(self.peak_normal,self.normal)
                self.peak_strain=max(self.peak_strain,self.strain)
                if self.phase in ('Traccionar','Mantener exposicion'):
                    if self.bilateral:self.grasp_contact_steps+=1;self.lost_grasp_steps=0
                    else:self.lost_grasp_steps+=1
                if self.supervisor.state in ('RUNNING','PAUSED'):
                    if self.force>self.cfg.force_limit_n:self.stop('force_limit')
                    elif self.normal>self.cfg.normal_force_limit_n:self.stop('grip_compression_limit')
                    elif self.strain>self.cfg.strain_limit:self.stop('strain_limit')
                    elif self.lost_grasp_steps>=50:self.stop('grasp_lost')
                    elif any(c[9]>.005 and c[1] in self.node_set|{self.robot,self.grip_core}
                             for c in p.getContactPoints(bodyB=self.protected)):self.stop('protected_region')
                    elif any(c[9]>.01 for c in p.getContactPoints(self.robot,self.floor)):self.stop('instrument_floor_contact')
                if self.supervisor.state=='STOPPED':
                    if self.stop_pose is None:self.stop_pose=self.tip()
                    self.max_stop_drift=max(self.max_stop_drift,norm(sub(self.tip(),self.stop_pose)))
                    self.max_stopped_command_delta=max(self.max_stopped_command_delta,
                        max(abs(a-b) for a,b in zip(self.stop_commands,self.joint_targets())))
                if self.steps%50==0:
                    self.samples.append({'time_s':self.steps*DT,'phase':self.phase,'state':self.supervisor.state,
                        'traction_n':self.force,'normal_contact_sum_n':self.normal,
                        'max_axial_tensile_strain':self.strain,'max_displacement_mm':self.displacement*1000,
                        'bilateral_contact':self.bilateral,'tip_m':self.tip(),'visible_fraction':self.visibility()})
            if self.record and self.steps%100==0:self.capture()
            if self.gui and self.steps%50==0:self.update_visual()
            if self.realtime:time.sleep(max(0,DT-(time.perf_counter()-started)))

    def perform_work(self):
        super().perform_work()
        if self.work_complete and self.supervisor.state=='RUNNING':
            self.phase='Mantener coordinacion'
            self.work_active=True
            self.advance(round(self.extra_hold_s/DT))
            self.work_active=False

    def run(self,auto_authorize=False):
        report=super().run(auto_authorize)
        report.update(coordinated_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            grip_regulation=self.grip_regulation,grip_compression_target_n=.45,
            peak_grip_slip_mm=self.peak_grip_slip*1000,peak_grip_torque_nm=self.peak_grip_torque,
            min_grip_torque_nm=self.min_grip_torque,max_stopped_grip_torque_delta=self.stop_grip_torque_delta,
            extra_hold_s=self.extra_hold_s,grip_samples=self.grip_samples)
        report['angular_contact_radius_m']=self.angular_contact_radius_m
        return report
