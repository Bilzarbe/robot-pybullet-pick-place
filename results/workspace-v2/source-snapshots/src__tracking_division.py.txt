"""Integrated wrist-aware access and closed-loop local synthetic division.

Phase-specific geometric visibility, native contact telemetry and bounded cuts;
not anatomical scissors, stump closure, hemostasis or clinical autonomy.
"""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
import pybullet as p
from PIL import Image,ImageDraw
from adaptive_access import AdaptiveAccess,Scenario,TissueConfig,ROOT
from synthetic_division import SyntheticDivision
from synthetic_appendix import DT,norm,sub


class TrackingDivision(SyntheticDivision,AdaptiveAccess):
    def __init__(self,*args,occlude_site=False,blade_normal_limit=.8,blade_resultant_limit=.25,
                 stop_after_first_pass=False,**kwargs):
        self.tracking_samples=[]
        self.site_samples=[]
        self.phase_target_events=[]
        self.contact_task_verified=False
        self.peak_blade_normal=0.
        self.peak_blade_resultant=0.
        self.cut_site_minimum=1.
        self.cut_context_minimum=1.
        self.occlude_site=occlude_site
        self.blade_normal_limit=blade_normal_limit
        self.blade_resultant_limit=blade_resultant_limit
        self.stop_after_first_pass=stop_after_first_pass
        if not (np.isfinite(blade_normal_limit) and np.isfinite(blade_resultant_limit)
                and blade_normal_limit>0 and blade_resultant_limit>0):
            raise ValueError('Blade contact limits must be finite and positive')
        self.stopped_edge_count=None
        self.max_stopped_edge_delta=0
        super().__init__(*args,**kwargs)

    def setup(self):
        super().setup()
        # Cosmetic bed change only; collision geometry remains identical.
        p.changeVisualShape(self.floor,-1,rgbaColor=[.72,.42,.39,1])
        self.authorized_edge_keys=[list(sorted((a,b))) for a,b,*_ in self.edges
                                  if (a<self.seam_index)!=(b<self.seam_index)]

    def target_surface_points(self,rings,count=3):
        xyz=np.array(self.positions).reshape(self.cfg.rings,self.cfg.sectors,3)
        result=[]
        for ring in rings:
            low=ring-1 if ring<self.seam_ring else ring
            candidates=[]
            centers=xyz.mean(axis=1)
            # Use actual face centers and outward normals on each retained lip,
            # not vertices of opaque collision spheres or removed seam faces.
            for face in self.faces:
                rows={i//self.cfg.sectors for i in face}
                if rows!={low,low+1}:continue
                a,b,c=(np.array(self.positions[i]) for i in face)
                normal=np.cross(b-a,c-a);length=np.linalg.norm(normal)
                if length<1e-12:continue
                normal/=length;center=(a+b+c)/3
                axis=np.mean([centers[i//self.cfg.sectors] for i in face],axis=0)
                if np.dot(normal,center-axis)<0:normal=-normal
                view=np.array(self.eye)-center;score=float(np.dot(normal,view)/np.linalg.norm(view))
                if score>0:candidates.append((score,center+normal*.00005))
            for _,point in sorted(candidates,key=lambda x:x[0],reverse=True)[:count]:
                result.append((point,None))
        return result

    def surface_view(self,rings,ignore_worker,count=3):
        visible=0;points=self.target_surface_points(rings,count)
        for target,target_body in points:
            target=target.tolist();direction=np.array(target)-self.eye
            blocked=False;start=np.array(self.eye)
            for _ in range(10):
                hit=p.rayTest(start.tolist(),target)[0]
                # Particle collision proxies are optically invisible; their
                # continuous surface is tested below. Counting other particles
                # as opaque double-counted and inflated the rendered surface.
                if hit[0] in (-1,target_body) or hit[0] in self.node_set:break
                if ignore_worker and hit[0]==self.worker.robot:
                    start=np.array(hit[3])+direction/max(np.linalg.norm(direction),1e-9)*.00005
                    continue
                blocked=True;break
            else:blocked=True
            if blocked:continue
            if not any(self.ray_triangle(self.eye,sub(target,self.eye),self.positions[a],self.positions[b],self.positions[c])
                       for a,b,c in self.faces):visible+=1
        return visible/(len(rings)*count)

    def tissue_exposure(self):
        if self.division_stage:return self.surface_view((self.seam_ring-1,self.seam_ring),True)
        return super().tissue_exposure()

    def context_view(self):
        if self.division_stage:return self.surface_view((self.seam_ring-2,self.seam_ring+1),False,4)
        return super().context_view()

    def read_metrics(self):
        contacts=super().read_metrics()
        if self.division_stage and self.worker is not None:
            blade_contacts=[c for c in p.getContactPoints(bodyA=self.worker.robot) if c[2] in self.node_set|{self.grip_core} and c[9]>0]
            total=np.zeros(3);normal=0.
            for c in blade_contacts:
                normal+=c[9]
                total+=np.array(c[7])*c[9]+np.array(c[11])*c[10]+np.array(c[13])*c[12]
            resultant=float(np.linalg.norm(total))
            self.peak_blade_normal=max(self.peak_blade_normal,normal)
            self.peak_blade_resultant=max(self.peak_blade_resultant,resultant)
            if self.supervisor.state in ('RUNNING','PAUSED'):
                if normal>self.blade_normal_limit:self.stop('blade_compression_limit')
                elif resultant>self.blade_resultant_limit:self.stop('blade_resultant_limit')
            if self.steps%50==0:
                site=self.tissue_exposure();context=self.context_view()
                self.cut_site_minimum=min(self.cut_site_minimum,site)
                self.cut_context_minimum=min(self.cut_context_minimum,context)
                self.site_samples.append({'step':self.steps,'phase':self.phase,'state':self.supervisor.state,
                    'site_exposure_fraction':site,'context_visible_fraction':context,
                    'site_raw_visible_fraction':self.surface_view((self.seam_ring-1,self.seam_ring),False),
                    'blade_normal_sum_n':normal,'blade_resultant_n':resultant,
                    'remaining_spring_edges':len(self.edges),'bilateral_grasp':self.bilateral})
        if self.supervisor.state=='STOPPED':
            if self.stopped_edge_count is None:self.stopped_edge_count=len(self.edges)
            self.max_stopped_edge_delta=max(self.max_stopped_edge_delta,abs(len(self.edges)-self.stopped_edge_count))
        return contacts

    def track_to_section(self,offset=(0,0,0),budget_s=1.,tolerance=.00065):
        """Re-observe every 40 ms, limit each target step to 0.3 mm."""
        for _ in range(round(budget_s/.04)):
            if self.supervisor.state!='RUNNING':return False
            center=self.cut_target_center()
            goal=center+np.array(offset)
            delta=goal-np.array(self.worker.tip());error=float(np.linalg.norm(delta))
            self.tracking_samples.append({'step':self.steps,'section_center_m':center.tolist(),
                'requested_tip_m':goal.tolist(),'tip_error_mm':error*1000,'jaw_rad':self.worker.jaw})
            if error<=tolerance:return True
            delta*=min(1.,.0003/max(error,1e-9))
            self.worker_move((np.array(self.worker.tip())+delta).tolist(),.04)
        return False

    def cut_target_center(self):
        left,right=self.seam_centers()
        if self.removed_edges:
            bridges=[e for e in self.edges if (e[0]<self.seam_index)!=(e[1]<self.seam_index)]
            if bridges:
                # Once the lips open, their mean is empty space. Follow an
                # actual remaining authorized material bridge instead.
                a,b,*_=max(bridges,key=lambda e:norm(sub(self.positions[e[0]],self.positions[e[1]]))/e[2])
                return (np.array(self.positions[a])+self.positions[b])/2
        return (left+right)/2

    def apply_division(self):
        target=self.cut_target_center();left,right=self.seam_centers()
        distance=norm(sub(self.worker.tip(),target))
        if self.supervisor.state!='RUNNING':return
        if not self.division_authorized:self.stop('division_not_authorized');return
        if not self.bilateral:self.stop('division_without_grasp');return
        if distance>.0015:self.stop('blade_not_in_division_zone');return
        if self.dry_cut:self.stop('division_disabled_control');return
        # Authorization remains the same structural cross-section, not a
        # moving permission to cut any nearby edge of the tube.
        crossing=lambda a,b:(a<self.seam_index)!=(b<self.seam_index)
        removed=[e for e in self.edges if crossing(e[0],e[1]) and
            norm(sub((np.array(self.positions[e[0]])+self.positions[e[1]])/2,self.worker.tip()))<=.0035]
        keys={tuple(sorted(e[:2])) for e in removed}
        self.edges=[e for e in self.edges if tuple(sorted(e[:2])) not in keys]
        self.edge_a=np.array([e[0] for e in self.edges],dtype=int)
        self.edge_b=np.array([e[1] for e in self.edges],dtype=int)
        self.rest_lengths=np.array([e[2] for e in self.edges]);self.edge_scales=np.array([e[3] for e in self.edges])
        self.reference_lengths={k:v for k,v in self.reference_lengths.items() if tuple(sorted(k)) not in keys}
        before=len(self.faces)
        self.faces=[face for face in self.faces if not any(tuple(sorted((face[i],face[(i+1)%3]))) in keys for i in range(3))]
        self.removed_edges+=len(removed);self.divided=self.removed_edges>0 and not self.base_connected_to_distal()
        self.division_events.append({'step':self.steps,'kind':'local_authorized_bridge_division',
            'authorized':True,'blade_tip_m':self.worker.tip(),'local_bridge_target_m':target.tolist(),
            'section_ring_center_m':((left+right)/2).tolist(),'tip_to_local_target_mm':distance*1000,
            'virtual_blade_radius_mm':3.5,'removed_edge_count':len(removed),'removed_edge_keys':[list(k) for k in sorted(keys)],
            'farthest_removed_link_midpoint_mm':max((norm(sub((np.array(self.positions[a])+self.positions[b])/2,self.worker.tip())) for a,b,*_ in removed),default=0)*1000,
            'removed_surface_faces':before-len(self.faces),'base_connected_to_distal':self.base_connected_to_distal(),
            'bilateral_retractor_grasp':self.bilateral})
        self.update_visual()
        if self.stop_after_first_pass:self.stop('scripted_stop_after_first_cut_pass')

    def perform_work(self):
        # This integrates access planning and division instead of maintaining
        # the two previous experiments as separate controllers.
        AdaptiveAccess.perform_work(self)
        if self.supervisor.state!='RUNNING' or not self.work_complete:return
        self.contact_task_verified=True
        self.phase='Esperar autorizacion de division (K)'
        if not self.division_authorized:
            if not self.gui:self.stop('division_not_authorized');return
            while not self.division_authorized and self.supervisor.state!='STOPPED':self.advance(1)
        if self.supervisor.state!='RUNNING':return
        self.division_stage=True;self.work_active=True
        self.phase_target_events.append({'step':self.steps,'from':'floor_roi_and_separate_patch',
            'to':'visible_surface_of_current_tube_section','site_rays':6,'context_rays':8,
            'site_goal':.8,'context_goal':.4})
        self.phase='Aproximar seccion observada'
        print(self.phase,flush=True)
        a,b=self.seam_centers();center=(a+b)/2
        self.initial_seam_gap=float(np.linalg.norm(b-a))
        allowed=range((self.seam_ring-2)*self.cfg.sectors,(self.seam_ring+2)*self.cfg.sectors)
        self.permitted_work_nodes={self.nodes[i] for i in allowed}
        if self.occlude_site:
            from dvrk_pick_place import DvrkScene
            plate=DvrkScene.box([.06,.06,.002],(center+[0,0,.04]).tolist(),[.15,.15,.15,1])
            # Optical fault injection: real ray geometry, no mechanical impact
            # on the instruments. These exclusions exist only in this control.
            for robot in (self.robot,self.worker.robot):
                for link in range(-1,p.getNumJoints(robot)):p.setCollisionFilterPair(plate,robot,-1,link,0)
            for body in self.nodes+[self.grip_core,self.pad]:p.setCollisionFilterPair(plate,body,-1,-1,0)
        # Establish observability before entering the region, under unchanged
        # exposure/context thresholds. Native camera is still virtual, not ECM.
        if self.tissue_exposure()<.8 or self.context_view()<.5:self.reframe_virtual_camera()
        self.advance(50)
        if self.supervisor.state!='RUNNING':return
        self.worker.jaw=.18
        if not self.choose_wrist([(center+[0,0,.009]).tolist(),center.tolist()]):
            self.stop('no_safe_division_orientation');return
        self.worker_move((center+[0,0,.009]).tolist(),.4)
        if not self.track_to_section((self.blade_offset_m,0,0),1.6):
            if self.supervisor.state=='RUNNING':self.stop('section_tracking_budget')
            return
        if self.stop_before_division:self.stop('scripted_stop_before_division');return
        self.phase='Cerrar herramienta siguiendo la seccion'
        for closure in range(5):
            if self.supervisor.state!='RUNNING':return
            self.worker.jaw=.18*(1-(closure+1)/5)
            self.advance(20)
            if not self.track_to_section((self.blade_offset_m,0,0),.4):
                if self.supervisor.state=='RUNNING':self.stop('section_tracking_budget')
                return
        for _ in range(8):
            if self.supervisor.state!='RUNNING' or self.divided:break
            self.apply_division()
            if self.divided or self.supervisor.state!='RUNNING':break
            # Aim at the remaining link furthest from the local center, within
            # a 1 mm offset; retain 1.5 mm gate and 3.5 mm cutting envelope.
            if not self.track_to_section((self.blade_offset_m,0,0),1.2):
                if self.supervisor.state=='RUNNING':self.stop('section_tracking_budget')
                break
        if not self.divided:
            if self.supervisor.state=='RUNNING':self.stop('incomplete_division')
            return
        if self.supervisor.state!='RUNNING':return
        self.phase='Retirar herramienta de la seccion separada'
        self.worker.jaw=.18
        a,b=self.seam_centers();center=(a+b)/2
        self.worker_move((center+[0,0,.014]).tolist(),.4)
        self.worker_move((center+[-.018,.008,.035]).tolist(),.4)
        self.permitted_work_nodes=set()
        if self.supervisor.state!='RUNNING':return
        self.phase='Elevar segmento separado bajo observacion'
        self.move((np.array(self.tip())+[0,0,.004]).tolist(),.5)
        self.advance(300)
        a,b=self.seam_centers();self.final_seam_gap=float(np.linalg.norm(b-a))
        self.work_active=False
        # Keep the section as the camera/hold target through the final report.

    def camera_target(self):
        if self.division_stage and hasattr(self,'seam_ring'):
            a,b=self.seam_centers();return ((a+b)/2).tolist()
        return (np.array(self.roi_center)+[0,0,.004]).tolist()

    def capture(self):
        self.update_visual()
        view=p.computeViewMatrix(self.eye,self.camera_target(),[0,1,0])
        projection=p.computeProjectionMatrixFOV(35,800/600,.0005,1)
        pixels=p.getCameraImage(800,600,view,projection,renderer=p.ER_TINY_RENDERER)[2]
        raw=pixels.tobytes() if hasattr(pixels,'tobytes') else bytes(pixels)
        frame=Image.frombytes('RGBA',(800,600),raw).convert('RGB');draw=ImageDraw.Draw(frame)
        draw.rectangle((0,0,800,78),fill=(24,42,52))
        draw.text((12,8),'CAMARA VIRTUAL | 2 PSM | Muneca orientada y seguimiento local | Fantoma',fill='white')
        draw.text((12,26),self.phase+' | '+self.supervisor.state,fill=(160,230,190))
        draw.text((12,44),f'Enlaces cortados {self.removed_edges} | Contacto herramienta max {self.peak_blade_normal:.3f} N',fill='white')
        draw.text((12,61),'Guia geometrica del simulador | Sin anatomia ni tijeras validadas',fill='white')
        if hasattr(self,'seam_ring'):
            xyz=np.array(self.positions).reshape(self.cfg.rings,self.cfg.sectors,3)
            rings=[xyz[self.seam_ring-1],xyz[self.seam_ring]] if self.divided else [(xyz[self.seam_ring-1]+xyz[self.seam_ring])/2]
            matrix=np.array(projection).reshape(4,4,order='F')@np.array(view).reshape(4,4,order='F')
            for ring in rings:
                projected=[]
                for point in ring:
                    clip=matrix@np.r_[point,1.]
                    if clip[3]<=0:continue
                    uv=clip[:2]/clip[3];projected.append(((uv[0]+1)*400,(1-uv[1])*300))
                if len(projected)>2:draw.line(projected+[projected[0]],fill=(125,225,160) if self.divided else (255,190,75),width=2)
        self.frames.append(frame)
        if self.divided and self.division_frame is None:self.division_frame=frame.copy()

    def run(self,auto_authorize=False):
        report=super().run(auto_authorize)
        report['inherited_pipeline_success']=report['success']
        report['success']=bool(self.supervisor.state=='COMPLETED' and self.contact_task_verified and
            self.divided and not self.base_connected_to_distal() and self.final_seam_gap-self.initial_seam_gap>.002
            and self.bilateral and self.peak_force<=self.cfg.force_limit_n and self.peak_normal<=self.cfg.normal_force_limit_n
            and self.peak_strain<=self.cfg.strain_limit and self.site_samples and self.cut_site_minimum>=.8
            and self.cut_context_minimum>=.4 and self.peak_blade_normal<=self.blade_normal_limit
            and self.peak_blade_resultant<=self.blade_resultant_limit)
        report.update(tracking_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            tracking_samples=self.tracking_samples,cut_site_samples=self.site_samples,
            phase_target_events=self.phase_target_events,minimum_cut_site_exposure=self.cut_site_minimum if self.site_samples else None,
            site_sampling_note='Three most camera-facing retained triangle centers per cut lip, eight surrounding face-center samples; collision particles are optically invisible and the full continuous mesh is tested.',
            minimum_cut_context=self.cut_context_minimum if self.site_samples else None,peak_blade_normal_sum_n=self.peak_blade_normal,
            blade_normal_limit_n=self.blade_normal_limit,blade_resultant_limit_n=self.blade_resultant_limit,
            authorized_edge_keys=self.authorized_edge_keys,max_stopped_edge_count_delta=self.max_stopped_edge_delta,
            peak_blade_resultant_n=self.peak_blade_resultant,
            success_definition='Contact task, complete graph separation, >2 mm gap increase, bilateral hold, unchanged force/strain limits and phase-specific cut-site observability.',
            blade_force_note='Native contact proxy on particle tissue, not a model or calibration of cutting force.')
        return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--auto-authorize',action='store_true');parser.add_argument('--authorize-division',action='store_true')
    parser.add_argument('--no-grip',action='store_true');parser.add_argument('--yaw',type=float,default=0)
    parser.add_argument('--record',type=Path);parser.add_argument('--output',type=Path,default=ROOT/'results/tracking-v2/latest.json')
    args=parser.parse_args();scene=TrackingDivision(record=bool(args.record),no_grip=args.no_grip,
        authorize_division=args.authorize_division,scenario=Scenario(yaw_deg=args.yaw))
    try:
        report=scene.run(args.auto_authorize)
        if args.record:
            scene.capture();scene.frames.extend([scene.frames[-1]]*8);args.record.parent.mkdir(parents=True,exist_ok=True)
            scene.frames[0].save(args.record,save_all=True,append_images=scene.frames[1:],duration=100,loop=0)
            scene.frames[-1].save(args.record.with_suffix('.png'))
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(json.dumps(report,indent=2,allow_nan=False),encoding='utf-8')
        print({k:report[k] for k in ('success','state','stop_reason','removed_spring_edges','minimum_cut_site_exposure','minimum_cut_context','wall_seconds')},flush=True)
    finally:
        if p.isConnected(scene.client):p.disconnect(scene.client)
    return 0 if report['success'] else 1

if __name__=='__main__':raise SystemExit(main())
