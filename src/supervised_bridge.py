"""Review partial division before bounded, newly authorized bridge tracking.

STOP is terminal. Review is a separate pause before attempting the remaining
bridge, never an automatic restart after contact, force or operator stops.
"""
import hashlib
from pathlib import Path
import numpy as np
from bridge_division import BridgeDivision
from synthetic_appendix import Supervisor


class ReviewSupervisor(Supervisor):
    def __init__(self):
        super().__init__()
        self.review_pending=False

    def resume(self,step):
        if not self.review_pending:super().resume(step)


class SupervisedBridge(BridgeDivision):
    def __init__(self,*args,recovery_action='withhold',**kwargs):
        if recovery_action not in ('withhold','authorize','stop'):
            raise ValueError('Unknown scripted review action')
        self.recovery_action=recovery_action
        self.recovery_events=[]
        self.review_snapshot=None
        self.review_max_command_delta=0.
        self.review_max_edge_delta=0
        self.recovery_tracking_start=None
        super().__init__(*args,**kwargs)
        self.supervisor=ReviewSupervisor()

    def read_metrics(self):
        contacts=super().read_metrics()
        if (self.supervisor.state=='RUNNING' and self.recovery_tracking_start is not None
                and not self.divided and self.steps-self.recovery_tracking_start>=3000):
            self.stop('recovery_elapsed_budget')
        if self.review_snapshot is not None and self.supervisor.review_pending:
            commands=self.joint_targets()+self.worker.joint_targets()+[self.grip_torque]
            delta=max(abs(a-b) for a,b in zip(commands,self.review_snapshot['commands']))
            self.review_max_command_delta=max(self.review_max_command_delta,delta)
            self.review_max_edge_delta=max(self.review_max_edge_delta,
                abs(len(self.edges)-self.review_snapshot['edges']),
                int(tuple(sorted(tuple(sorted(e[:2])) for e in self.edges))!=self.review_snapshot['edge_keys']))
        return contacts

    def authorize_recovery(self,source):
        """Explicit consent is only valid for a current, safe review pause."""
        conditions={
            'review_pause':self.supervisor.state=='PAUSED' and self.supervisor.review_pending,
            'bilateral_grasp':bool(self.bilateral),
            'force':self.force<=self.cfg.force_limit_n,
            'normal':self.normal<=self.cfg.normal_force_limit_n,
            'strain':self.strain<=self.cfg.strain_limit,
            'observability':self.tissue_exposure()>=.8 and self.context_view()>=.4,
            'partial_connected':0<self.removed_edges<40 and self.base_connected_to_distal(),
            'commands_held':self.review_max_command_delta==0,
            'topology_held':self.review_max_edge_delta==0,
        }
        accepted=all(conditions.values())
        self.recovery_events.append({'step':self.steps,'kind':'new_recovery_authorization',
            'source':source,'accepted':accepted,'checks':conditions})
        if accepted:
            self.supervisor.review_pending=False
            self.division_authorized=True
            self.supervisor.transition('RUNNING','explicit_partial_bridge_recovery',self.steps)
            self.recovery_tracking_start=self.steps
        return accepted

    def apply_division(self):
        super().apply_division()
        if self.supervisor.state!='RUNNING' or self.divided or not self.removed_edges:return
        self.supervisor.review_pending=True
        self.division_authorized=False
        self.review_snapshot={'commands':self.joint_targets()+self.worker.joint_targets()+[self.grip_torque],
            'edges':len(self.edges),'edge_keys':tuple(sorted(tuple(sorted(e[:2])) for e in self.edges))}
        self.supervisor.pause(self.steps)
        self.phase='Revision de corte parcial: U autoriza recuperacion; S detiene'
        self.recovery_events.append({'step':self.steps,'kind':'partial_bridge_review',
            'removed_edges':self.removed_edges,'remaining_keys':[list(sorted(e[:2])) for e in self.edges
                if (e[0]<self.seam_index)!=(e[1]<self.seam_index)],
            'topology_restored':False})
        # Physics and all live guards continue; R cannot release this review.
        if self.gui:
            while self.supervisor.state=='PAUSED':self.advance(1)
        else:
            self.advance(200)
            if self.recovery_action=='authorize':
                if not self.authorize_recovery('scripted_test_new_authorization'):
                    self.stop('recovery_preconditions_failed')
            elif self.recovery_action=='stop':self.stop('operator_stop_during_review_test')
            else:self.stop('recovery_not_authorized')

    def track_to_section(self,offset=(0,0,0),budget_s=1.,tolerance=.00065):
        if self.removed_edges and not self.divided:
            if self.recovery_tracking_start is None:
                self.stop('recovery_not_authorized');return False
        return super().track_to_section(offset,budget_s,tolerance)

    def worker_move(self,point,seconds=.30):
        if (self.recovery_tracking_start is not None and not self.divided
                and self.steps-self.recovery_tracking_start>3000):
            self.stop('recovery_elapsed_budget');return
        return super().worker_move(point,seconds)

    def run(self,auto_authorize=False):
        r=super().run(auto_authorize)
        r.update(recovery_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            recovery_events=self.recovery_events,review_max_command_delta=self.review_max_command_delta,
            review_max_edge_count_delta=self.review_max_edge_delta,
            recovery_note='Separate pre-recovery review; fresh consent, unchanged topology, 3 s simulated tracking budget checked every physical step. STOP remains terminal.')
        return r
