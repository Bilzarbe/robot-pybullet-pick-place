"""Millimetre-scale contact cache configuration for the synthetic benchmark."""
import hashlib
from pathlib import Path
import pybullet as p
from observed_division import ObservedDivision,Scenario,TissueConfig,ROOT


class ContactStableDivision(ObservedDivision):
    def setup(self):
        super().setup()
        # Match the numerical scale already used by the rigid PSM benchmark.
        # Apply before authorization; no bodies, contacts or states are reset.
        p.setPhysicsEngineParameter(numSolverIterations=150,contactBreakingThreshold=.0005,
                                    deterministicOverlappingPairs=1)

    def run(self,auto_authorize=False):
        r=super().run(auto_authorize)
        r.update(contact_stable_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            contact_solver_iterations=150,contact_breaking_threshold_m=.0005,
            physics_parameters=p.getPhysicsEngineParameters(),experimental_grasp_changes_enabled=False,
            controller='historical v2 mechanics, millimetre-scale contact cache and expanded virtual section observation',
            numerical_contact_note='Numerical contact parameters changed, not calibrated tissue or hardware; unchanged 1 ms macro-step, force/strain alarms and angular friction radius.')
        return r
