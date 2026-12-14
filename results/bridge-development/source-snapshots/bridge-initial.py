"""Local bridge approach above collision particles; synthetic benchmark only."""
import hashlib
from pathlib import Path
import numpy as np
import pybullet as p
from contact_stable_division import ContactStableDivision


class BridgeDivision(ContactStableDivision):
    def __init__(self,*args,bridge_clearance_m=.001,**kwargs):
        self.bridge_clearance_m=bridge_clearance_m
        self.stop_contacts=[]
        super().__init__(*args,**kwargs)

    def stop(self,reason):
        if self.worker is not None and self.supervisor.state!='STOPPED':
            self.stop_contacts.append({'step':self.steps,'reason':reason,
                'contacts':[{'node':self.nodes.index(c[2]) if c[2] in self.node_set else None,
                    'body':c[2],'link':c[3],'normal_n':c[9],'distance_m':c[8]}
                    for c in p.getContactPoints(bodyA=self.worker.robot) if c[9]>.001]})
        return super().stop(reason)

    def track_to_section(self,offset=(0,0,0),budget_s=1.,tolerance=.00065):
        if self.removed_edges and not self.divided:
            # Approach material from above instead of driving the jaw midpoint
            # into low-lying particle proxies. The original 1.5 mm cut gate,
            # 3.5 mm envelope and all runtime guards remain unchanged.
            offset=np.array(offset)+[0,0,self.bridge_clearance_m]
            budget_s=2.4
            tolerance=.0002
        return super().track_to_section(offset,budget_s,tolerance)

    def run(self,auto_authorize=False):
        report=super().run(auto_authorize)
        report.update(bridge_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            bridge_clearance_m=self.bridge_clearance_m,stop_contacts=self.stop_contacts,
            final_node_positions_m=self.positions)
        return report
