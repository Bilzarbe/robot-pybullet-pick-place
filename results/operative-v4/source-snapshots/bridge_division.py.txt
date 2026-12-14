"""Local bridge approach above collision particles; synthetic benchmark only."""
import hashlib
from pathlib import Path
import numpy as np
import pybullet as p
from contact_stable_division import ContactStableDivision


class BridgeDivision(ContactStableDivision):
    def __init__(self,*args,bridge_clearance_m=.0011,**kwargs):
        self.bridge_clearance_m=bridge_clearance_m
        self.stop_contacts=[]
        self.bridge_key=None
        self.bridge_target_events=[]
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
            # Lock one material edge for this pass. Choosing maximum extension
            # every observation alternated between two bridges ~3 mm apart.
            bridges=[e for e in self.edges if (e[0]<self.seam_index)!=(e[1]<self.seam_index)]
            base=np.mean(self.positions[:self.cfg.sectors],axis=0)
            # Work from the bridge farther from the fixed base first. The
            # proximal bridge can draw the wrist against the base particles.
            selected=max(bridges,key=lambda e:np.linalg.norm(
                (np.array(self.positions[e[0]])+self.positions[e[1]])/2-base))
            self.bridge_key=tuple(selected[:2])
            self.bridge_target_events.append({'step':self.steps,'edge_key':list(self.bridge_key)})
            for _ in range(60):
                if self.supervisor.state!='RUNNING':return False
                center=self.cut_target_center();tip=np.array(self.worker.tip())
                direction=tip-center;distance=float(np.linalg.norm(direction))
                # Reach the original cutting gate from the current side rather
                # than inserting the physical jaw midpoint into a spring.
                goal=center+direction/max(distance,1e-9)*self.bridge_clearance_m+np.array(offset)
                error=float(np.linalg.norm(goal-tip))
                self.tracking_samples.append({'step':self.steps,'section_center_m':center.tolist(),
                    'requested_tip_m':goal.tolist(),'tip_error_mm':error*1000,
                    'jaw_rad':self.worker.jaw,'locked_bridge_key':list(self.bridge_key),
                    'tip_to_material_bridge_mm':distance*1000})
                # The measured cut gate is 1.5 mm. Stop approaching with a
                # 0.05 mm reserve rather than forcing unnecessary insertion.
                if error<=.00035:return True
                delta=goal-tip;delta*=min(1.,.0003/max(error,1e-9))
                self.worker_move((tip+delta).tolist(),.04)
            return False
        return super().track_to_section(offset,budget_s,tolerance)

    def planner_snapshot(self):
        super().planner_snapshot()
        if self.removed_edges and not self.divided:
            # The continuous visual mesh omits the 1 mm collision spheres.
            # Include every non-permitted particle in the isolated planner.
            shape=p.createCollisionShape(p.GEOM_SPHERE,radius=self.cfg.particle_radius_m,
                physicsClientId=self.planner)
            for i,body in enumerate(self.nodes):
                if body in self.permitted_work_nodes:continue
                self.plan_objects.append(p.createMultiBody(0,shape,-1,self.positions[i],
                    physicsClientId=self.planner))

    def cut_target_center(self):
        if self.bridge_key is not None and any(tuple(e[:2])==self.bridge_key for e in self.edges):
            a,b=self.bridge_key
            return (np.array(self.positions[a])+self.positions[b])/2
        return super().cut_target_center()

    def run(self,auto_authorize=False):
        report=super().run(auto_authorize)
        report.update(bridge_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            bridge_clearance_m=self.bridge_clearance_m,stop_contacts=self.stop_contacts,
            bridge_target_events=self.bridge_target_events,
            final_node_positions_m=self.positions)
        return report
