"""Conservative delivery candidate: preserve v2 mechanics, expand site observation.

Experimental grasp/exposure variants remain separate and unvalidated for use.
"""
import hashlib
from pathlib import Path
from robust_division import RobustDivision,Scenario,TissueConfig,ROOT
from adaptive_access import AdaptiveAccess
from adaptive_exposure import AdaptiveExposure
from bimanual_exposure import BimanualExposure


class ObservedDivision(RobustDivision):
    # Keep the already evaluated physical controller. Only the virtual camera
    # bank and the explicitly optical fault enclosure come from RobustDivision.
    choose_action=AdaptiveExposure.choose_action
    move=BimanualExposure.move
    choose_wrist=AdaptiveAccess.choose_wrist
    find_route=AdaptiveAccess.find_route

    def __init__(self,*args,**kwargs):
        kwargs.setdefault('angular_contact_radius_m',.0008)
        super().__init__(*args,**kwargs)

    def run(self,auto_authorize=False):
        r=super().run(auto_authorize)
        r.update(observation_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            controller='historical v2 mechanics with expanded virtual cut-site observation',
            experimental_grasp_changes_enabled=False)
        return r
