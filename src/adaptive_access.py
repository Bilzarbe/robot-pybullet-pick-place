"""Wrist-aware access planning; geometric margins and runtime guards unchanged."""
import hashlib,math
from pathlib import Path
import numpy as np
import pybullet as p
from planned_coordination import PlannedCoordination
from coordinated_exposure import CoordinatedExposure,Scenario,TissueConfig,ROOT


class AdaptiveAccess(PlannedCoordination):
    def __init__(self,*args,**kwargs):
        self.wrist_selections=[]
        self.access_diagnostics=[]
        self.reference_worker_orientation=None
        self.seek_contact=False
        self.contact_acquired=False
        super().__init__(*args,**kwargs)

    def choose_wrist(self,targets):
        self.planner_snapshot()
        original=self.worker.orientation
        if self.reference_worker_orientation is None:self.reference_worker_orientation=original
        candidates=[original,self.reference_worker_orientation]
        for axis,angles in ((2,(-30,30,-60,60,-90,90,180)),(0,(-20,20)),(1,(-20,20))):
            for angle in angles:
                euler=[0.,0.,0.];euler[axis]=math.radians(angle)
                candidates.append(p.multiplyTransforms([0,0,0],p.getQuaternionFromEuler(euler),
                    [0,0,0],self.reference_worker_orientation)[1])
        tested=0
        for orientation in candidates:
            self.worker.orientation=orientation;tested+=1
            feasible=True
            for point in targets:
                try:q=self.worker.solve(list(point))
                except ValueError:feasible=False;break
                if not self.clear_configuration(q):feasible=False;break
            if feasible:
                self.wrist_selections.append({'step':self.steps,'candidates_tested':tested,
                    'old_orientation_xyzw':original,'selected_orientation_xyzw':orientation,
                    'targets_m':[list(x) for x in targets]})
                return True
        self.worker.orientation=original
        # Record what actually blocks the original pose, rather than calling
        # all failures an unspecified lack of corridor.
        blockers=[]
        for point in targets:
            try:q=self.worker.solve(list(point));self.clear_configuration(q)
            except ValueError:continue
            for label,body,margin in [('retractor',self.plan_a,.00075)]+[
                (f'obstacle-{i}',body,.00015) for i,body in enumerate(self.plan_objects)]:
                near=p.getClosestPoints(self.plan_b,body,margin,physicsClientId=self.planner)
                if near:blockers.append({'object':label,'minimum_distance_mm':min(c[8] for c in near)*1000,
                                        'worker_links':sorted({c[3] for c in near})})
        self.access_diagnostics.append({'step':self.steps,'candidates_tested':tested,'blockers':blockers})
        return False

    def reframe_virtual_camera(self):
        previous=self.eye[:];candidates=[]
        # A tilted wrist needs an oblique view, not only the previous narrow
        # near-vertical camera bank. This is virtual pose selection, not ECM.
        for radius,height in ((.03,.15),(.05,.09),(.06,.12)):
            for angle in np.linspace(0,2*math.pi,8,endpoint=False):
                self.eye=[self.roi_center[0]+radius*math.cos(angle),
                          self.roi_center[1]+radius*math.sin(angle),height]
                exposure,context=self.tissue_exposure(),self.context_view()
                if exposure>=.8 and context>=.5:
                    score=context+.1*exposure-.1*np.linalg.norm(np.array(self.eye)-previous)
                    candidates.append((score,self.eye[:]))
        self.eye=previous
        if not candidates:return False
        self.eye=max(candidates,key=lambda x:x[0])[1]
        self.camera_events.append({'step':self.steps,'old_eye_m':previous,'new_eye_m':self.eye[:],
            'kind':'virtual oblique camera selection; no ECM or validated endoscope trajectory'})
        return True

    def perform_work(self):
        if self.inject_guard:return CoordinatedExposure.perform_work(self)
        if not self.inject_guard:
            self.work_active=True
            for attempt in range(5):
                center=np.array(p.getBasePositionAndOrientation(self.pad)[0])
                targets=[(center+[dx,0,.0004]).tolist() for dx in (-.0007,.0007)]
                if self.choose_wrist(targets):break
                if self.strain>=.5 or attempt==4:
                    self.stop('no_safe_working_corridor');break
                tip=np.array(self.tip());direction=tip-np.array(self.roi_center);direction[2]=0
                direction/=max(np.linalg.norm(direction),1e-9)
                goal=tip+direction*.001+np.array([0,0,.0008])
                self.phase='Preparar acceso con orientacion de muneca'
                self.corridor_actions.append({'step':self.steps,'start_tip_m':tip.tolist(),'goal_tip_m':goal.tolist()})
                self.move(goal.tolist(),.2);self.advance(100)
                if self.supervisor.state!='RUNNING':break
            self.work_active=False
        if self.supervisor.state!='RUNNING':return
        self.work_active=True
        if not self.work_enabled:self.stop('working_task_not_authorized');return
        print('Acceder al parche con ruta tridimensional',flush=True)
        for dx in (-.0007,.0007):
            if self.supervisor.state!='RUNNING':break
            center=np.array(p.getBasePositionAndOrientation(self.pad)[0])
            self.phase='Aproximar contacto por corredor orientado'
            self.worker_move((center+[dx,0,.009]).tolist(),.5)
            self.phase='Buscar contacto por ruta lateral'
            self.seek_contact=True;self.contact_acquired=False
            before=self.pad_contacts
            self.worker_move((center+[dx,0,.0004]).tolist(),.8)
            self.seek_contact=False
            if self.supervisor.state!='RUNNING':break
            # Regulate the small indentation after first contact; retain the
            # existing >=1 mN and >=70 physical-contact-step success criteria.
            self.phase='Mantener contacto medido'
            for _ in range(8):
                if self.supervisor.state!='RUNNING':break
                force=sum(c[9] for c in p.getContactPoints(self.worker.robot,self.pad))
                if force<.0013:
                    tip=np.array(self.worker.tip());self.worker_move((tip+[0,0,-.00005]).tolist(),.02)
                else:self.advance(20)
            self.advance(100)
            event={'step':self.steps,'target_m':center.tolist(),'contact_steps':self.pad_contacts-before,
                   'tip_m':self.worker.tip()}
            self.work_events.append(event)
            if self.supervisor.state!='RUNNING':break
            if event['contact_steps']<70:self.stop('working_contact_not_established');break
            self.phase='Retirar por corredor orientado'
            self.worker_move((center+[dx,0,.009]).tolist(),.4)
        if self.supervisor.state=='RUNNING':
            self.phase='Retirar instrumento de trabajo'
            center=np.array(p.getBasePositionAndOrientation(self.pad)[0])
            self.worker_move((center+[-.012,.008,.032]).tolist(),.5)
            self.work_complete=len(self.work_events)==2 and all(e['contact_steps']>=70 for e in self.work_events)
            if self.work_complete:
                self.phase='Mantener coordinacion orientada';self.advance(round(self.extra_hold_s/.001))
        self.work_active=False

    def find_route(self,start,point):
        goal=np.array(point,dtype=float)
        try:destination=self.worker.solve(goal.tolist())
        except ValueError:return None
        if self.clear_path(start,destination):return [goal]
        if not self.clear_configuration(destination):return None
        current=np.array(self.worker.tip())
        for dx,dy in ((-.008,0),(.008,0),(0,-.008),(0,.008),(-.006,-.006),(-.006,.006),(.006,-.006),(.006,.006)):
            # Include low lateral entry and exit. Vertical-only hovering cannot
            # reach below an overhanging tube even when the endpoint is clear.
            for route in ([current+[dx,dy,.004],goal+[dx,dy,.008],goal],
                          [current+[dx,dy,0],goal+[dx,dy,0],goal]):
                previous=start;clear=True
                for waypoint in route:
                    try:q=self.worker.solve(waypoint.tolist())
                    except ValueError:clear=False;break
                    if not self.clear_path(previous,q):clear=False;break
                    previous=q
                if clear:return route
        return None

    def motor_segment(self,point,seconds):
        if self.supervisor.state!='RUNNING':return
        start=self.worker.arm[:]
        try:end=self.worker.solve(list(point))
        except ValueError:self.stop('working_arm_workspace');return
        count=max(1,round(seconds/.001));i=0
        while i<count and self.supervisor.state!='STOPPED':
            if self.supervisor.state!='RUNNING':self.advance(1);continue
            i+=1;t=i/count;blend=t*t*(3-2*t)
            self.worker.arm=[a+(b-a)*blend for a,b in zip(start,end)]
            self.work_commands+=1;self.advance(1)
            if self.seek_contact and sum(c[9] for c in p.getContactPoints(self.worker.robot,self.pad))>=.001:
                self.contact_acquired=True;return

    def worker_move(self,point,seconds=.30):
        if self.supervisor.state!='RUNNING':return
        if self.inject_guard:
            from bimanual_exposure import BimanualExposure
            return BimanualExposure.worker_move(self,point,seconds)
        self.planner_snapshot()
        requested=np.array(point,dtype=float);goals=[requested]
        if requested[2]>.006 and any(w in self.phase.lower() for w in ('aproximar','retirar')):
            goals += [requested+[dx,dy,0] for dx,dy in ((-.006,0),(.006,0),(0,-.006),(0,.006))]
        route=None
        for goal in goals:
            route=self.find_route(self.worker.arm[:],goal)
            if route:break
        event={'step':self.steps,'phase':self.phase,'requested_tip_m':requested.tolist(),
               'waypoints_m':[x.tolist() for x in route] if route else [],
               'outcome':'planned' if route else 'no_clear_sampled_path'}
        self.plans.append(event)
        if not route:self.stop('no_clear_working_path');return
        for waypoint in route:
            self.motor_segment(waypoint,seconds if len(route)==1 else max(.12,seconds/len(route)))
            if self.supervisor.state!='RUNNING' or (self.seek_contact and self.contact_acquired):break

    def run(self,auto_authorize=False):
        report=super().run(auto_authorize)
        report.update(access_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            wrist_selections=self.wrist_selections,access_diagnostics=self.access_diagnostics)
        return report
