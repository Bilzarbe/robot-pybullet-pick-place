"""Millimetre-scale contact cache configuration for the synthetic benchmark."""
import hashlib
import math
from pathlib import Path
import numpy as np
import pybullet as p
from observed_division import ObservedDivision,Scenario,TissueConfig,ROOT
from robust_division import RobustDivision
from synthetic_appendix import ExposureScene


class ContactStableDivision(ObservedDivision):
    def __init__(self,*args,**kwargs):
        self.contact_configuration_applied=False
        self.peak_core_penetration=0.
        super().__init__(*args,**kwargs)

    def advance(self,count,monitor=True):
        if not self.contact_configuration_applied:
            p.setPhysicsEngineParameter(numSolverIterations=80,contactBreakingThreshold=.0005,
                                        deterministicOverlappingPairs=1)
            self.contact_configuration_applied=True
        return super().advance(count,monitor)

    def setup(self):
        super().setup()
        # Fixed compliant penalty contacts before authorization, not a model
        # of real tissue. Do not mask compliance by permitting deep overlap.
        for body,link in ((self.robot,6),(self.robot,7),(self.grip_core,-1)):
            p.changeDynamics(body,link,contactStiffness=5000,contactDamping=2.)

    def read_metrics(self):
        contacts=super().read_metrics()
        penetration=max((-c[8] for c in contacts if c[2]==self.grip_core and c[3] in (6,7)),default=0.)
        self.peak_core_penetration=max(self.peak_core_penetration,penetration)
        if self.supervisor.state in ('RUNNING','PAUSED') and penetration>.0004:
            self.stop('grip_contact_penetration_limit')
        return contacts

    def choose_action(self):
        action=super().choose_action()
        return action if action is not None else RobustDivision.choose_action(self)

    def move(self,point,seconds):
        if self.phase=='Traccionar':return RobustDivision.move(self,point,seconds)
        return super().move(point,seconds)

    choose_wrist=RobustDivision.choose_wrist
    find_route=RobustDivision.find_route

    def relieve_load(self):
        # Feed proximally while preserving lateral exposure; returning toward
        # the initial tip had closed the working corridor in the −18° probe.
        theta=math.radians(self.scenario.yaw_deg)
        delta=-.0004*np.array([math.cos(theta),math.sin(theta),0.])
        for _ in range(6):
            if self.supervisor.state!='RUNNING' or self.strain<=.5:return
            start=np.array(self.tip());goal=start+delta
            event={'step':self.steps,'strain_before':self.strain,'goal_tip_m':goal.tolist(),
                   'kind':'proximal feed with lateral exposure retained'}
            self.load_relief_events.append(event)
            try:ExposureScene.move(self,goal.tolist(),.15)
            except ValueError:self.stop('kinematic_workspace_limit');return
            if self.supervisor.state=='RUNNING':self.advance(150)
            event['strain_after']=self.strain
            if self.supervisor.state!='RUNNING':return
            center=np.array(p.getBasePositionAndOrientation(self.pad)[0])
            if not self.choose_wrist([(center+[dx,0,.0004]).tolist() for dx in (-.0007,.0007)]):
                event['return_for_access']=True
                ExposureScene.move(self,start.tolist(),.15)
                if self.supervisor.state=='RUNNING':self.advance(150)
                return

    def run(self,auto_authorize=False):
        r=super().run(auto_authorize)
        r['success']=bool(r['success'] and self.peak_core_penetration<=.0004)
        r.update(contact_stable_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            contact_solver_iterations=80,contact_breaking_threshold_m=.0005,
            penalty_contact_stiffness_n_per_m=5000,penalty_contact_damping_ns_per_m=2.,
            peak_core_contact_penetration_mm=self.peak_core_penetration*1000,core_contact_penetration_limit_mm=.4,
            physics_parameters=p.getPhysicsEngineParameters(),experimental_grasp_changes_enabled=True,
            controller='compliant synthetic-core contacts, measured exposure and local division; simulator state',
            numerical_contact_note='Uncalibrated penalty contacts, no soft-tissue validation; 1 ms steps, unchanged force/strain alarms and angular friction radius; stop above 0.4 mm core overlap.')
        return r
