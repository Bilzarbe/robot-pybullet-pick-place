"""Supervised topological division of a synthetic tube held by two PSMs.

No anatomical stump closure, vessels, bleeding, energy or clinical procedure.
The original PSM gripper carries a virtual cutting envelope, not real scissors.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np
import pybullet as p
from PIL import Image,ImageDraw

from coordinated_exposure import CoordinatedExposure,Scenario,TissueConfig,ROOT
from synthetic_appendix import DT,norm,sub


class SyntheticDivision(CoordinatedExposure):
    def __init__(self,*args,authorize_division=False,dry_cut=False,blade_offset_m=0,
                 stop_before_division=False,**kwargs):
        self.division_authorized=authorize_division
        self.dry_cut=dry_cut
        self.blade_offset_m=blade_offset_m
        self.stop_before_division=stop_before_division
        self.division_events=[]
        self.divided=False
        self.removed_edges=0
        self.initial_seam_gap=0.
        self.final_seam_gap=0.
        self.camera_mode='operative'
        self.division_stage=False
        self.division_frame=None
        super().__init__(*args,**kwargs)

    def setup(self):
        super().setup()
        self.seam_ring=3
        self.seam_index=self.seam_ring*self.cfg.sectors
        self.initial_edges=len(self.edges)
        if self.gui:self.set_operative_camera()

    def set_operative_camera(self):
        target=np.array(self.roi_center)+[0,0,.004]
        delta=np.array(self.eye)-target
        p.resetDebugVisualizerCamera(float(np.linalg.norm(delta)),
            math.degrees(math.atan2(delta[0],-delta[1])),
            -math.degrees(math.atan2(delta[2],np.linalg.norm(delta[:2]))),target.tolist())

    def poll_operator(self):
        if not self.gui:return
        for key,state in p.getKeyboardEvents().items():
            if not state&p.KEY_WAS_TRIGGERED:continue
            if key in (ord('a'),ord('A')):self.supervisor.authorize('operator_keyboard',self.steps)
            if key in (ord('p'),ord('P')):self.supervisor.pause(self.steps)
            if key in (ord('r'),ord('R')):self.supervisor.resume(self.steps)
            if key in (ord('s'),ord('S'),27):self.stop('operator_stop')
            if key in (ord('k'),ord('K')) and self.supervisor.state=='RUNNING':
                self.division_authorized=True
            if key in (ord('c'),ord('C')):
                self.camera_mode='operative';self.set_operative_camera()
            if key in (ord('o'),ord('O')):
                self.camera_mode='overview';p.resetDebugVisualizerCamera(.17,35,-48,[0,0,.009])

    def reframe_virtual_camera(self):
        changed=super().reframe_virtual_camera()
        if changed and self.gui and self.camera_mode=='operative':self.set_operative_camera()
        return changed

    def seam_centers(self):
        xyz=np.array(self.positions).reshape(self.cfg.rings,self.cfg.sectors,3)
        return xyz[self.seam_ring-1].mean(axis=0),xyz[self.seam_ring].mean(axis=0)

    def base_connected_to_distal(self):
        adjacency={i:set() for i in range(len(self.nodes))}
        for a,b,*_ in self.edges:adjacency[a].add(b);adjacency[b].add(a)
        seen={0};queue=[0]
        while queue:
            for other in adjacency[queue.pop()]-seen:seen.add(other);queue.append(other)
        return bool(seen&set(range(len(self.nodes)-self.cfg.sectors,len(self.nodes))))

    def apply_division(self):
        left,right=self.seam_centers();center=(left+right)/2
        distance=norm(sub(self.worker.tip(),center))
        if self.supervisor.state!='RUNNING':return
        if not self.division_authorized:self.stop('division_not_authorized');return
        if not self.bilateral:self.stop('division_without_grasp');return
        if distance>.0015:self.stop('blade_not_in_division_zone');return
        if self.dry_cut:self.stop('division_disabled_control');return
        # All crossing links, including diagonal and bending links, must be
        # severed. Keeping a hidden bending spring would fake a separation.
        crossing=lambda a,b:(a<self.seam_index)!=(b<self.seam_index)
        removed=[e for e in self.edges if crossing(e[0],e[1]) and
                 norm(sub((np.array(self.positions[e[0]])+self.positions[e[1]])/2,self.worker.tip()))<=.0035]
        keys={tuple(sorted(e[:2])) for e in removed}
        covered=max((norm(sub((np.array(self.positions[a])+self.positions[b])/2,self.worker.tip()))
                     for a,b,*_ in removed),default=0)
        self.edges=[e for e in self.edges if tuple(sorted(e[:2])) not in keys]
        self.edge_a=np.array([e[0] for e in self.edges],dtype=int)
        self.edge_b=np.array([e[1] for e in self.edges],dtype=int)
        self.rest_lengths=np.array([e[2] for e in self.edges])
        self.edge_scales=np.array([e[3] for e in self.edges])
        self.reference_lengths={k:v for k,v in self.reference_lengths.items() if tuple(sorted(k)) not in keys}
        before_faces=len(self.faces)
        self.faces=[face for face in self.faces if not any(tuple(sorted((face[i],face[(i+1)%3]))) in keys
                                                        for i in range(3))]
        self.removed_edges+=len(removed)
        self.divided=bool(self.removed_edges) and not self.base_connected_to_distal()
        self.division_events.append({'step':self.steps,'kind':'spring_and_surface_topology_division',
            'authorized':True,'blade_tip_m':self.worker.tip(),'seam_center_m':center.tolist(),
            'tip_to_seam_mm':distance*1000,'virtual_blade_radius_mm':3.5,
            'farthest_removed_link_midpoint_mm':covered*1000,
            'removed_edge_count':len(removed),'removed_surface_faces':before_faces-len(self.faces),
            'base_connected_to_distal':self.base_connected_to_distal(),
            'bilateral_retractor_grasp':self.bilateral})
        self.update_visual()

    def perform_work(self):
        super().perform_work()
        if self.supervisor.state!='RUNNING' or not self.work_complete:return
        self.phase='Esperar autorizacion de division (K)'
        if not self.division_authorized:
            if not self.gui:self.stop('division_not_authorized');return
            while not self.division_authorized and self.supervisor.state!='STOPPED':self.advance(1)
        if self.supervisor.state!='RUNNING':return
        self.work_active=True
        self.division_stage=True
        self.phase='Aproximar zona de division sintetica'
        print(self.phase,flush=True)
        a,b=self.seam_centers();center=(a+b)/2
        self.initial_seam_gap=float(np.linalg.norm(b-a))
        allowed=range((self.seam_ring-2)*self.cfg.sectors,(self.seam_ring+2)*self.cfg.sectors)
        self.permitted_work_nodes={self.nodes[i] for i in allowed}
        self.worker_move((center+[0,0,.012]).tolist(),.45)
        self.worker.jaw=.18
        target=center+[self.blade_offset_m,0,0]
        self.worker_move(target.tolist(),.45)
        if self.supervisor.state!='RUNNING':return
        self.phase='Division mecanica del fantoma'
        if self.stop_before_division:self.stop('scripted_stop_before_division');return
        # Finite closing motion, followed by a measured geometric gate. No
        # tissue body is teleported or attached to the worker or retractor.
        i=0
        while i<100 and self.supervisor.state!='STOPPED':
            if self.supervisor.state!='RUNNING':self.advance(1);continue
            i+=1
            self.worker.jaw=.18*(1-i/100)
            self.advance(1)
        self.apply_division()
        for offset in ([0,.001,0],[0,-.001,0],[0,0,.001],[0,0,-.001]):
            if self.divided or self.supervisor.state!='RUNNING':break
            a,b=self.seam_centers()
            self.worker_move(((a+b)/2+offset).tolist(),.16)
            self.apply_division()
        if not self.divided and self.supervisor.state=='RUNNING':self.stop('incomplete_division')
        if not self.divided or self.supervisor.state!='RUNNING':return
        self.phase='Retirar instrumento de division'
        self.worker.jaw=.18
        self.worker_move((center+[0,0,.015]).tolist(),.4)
        self.worker_move((center+[-.018,.008,.035]).tolist(),.4)
        self.permitted_work_nodes=set()
        if self.supervisor.state!='RUNNING':return
        self.phase='Elevar segmento sintetico separado'
        self.move((np.array(self.tip())+[0,0,.004]).tolist(),.5)
        self.advance(300)
        a,b=self.seam_centers();self.final_seam_gap=float(np.linalg.norm(b-a))
        self.work_active=False
        self.division_stage=False

    def run(self,auto_authorize=False):
        report=super().run(auto_authorize)
        connected=self.base_connected_to_distal()
        division_success=(self.divided and not connected and self.final_seam_gap-self.initial_seam_gap>.002
                          and report['success'])
        report.update(contact_task_success=report['success'],success=bool(division_success),
            division_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            division_authorized=self.division_authorized,division_events=self.division_events,
            divided=self.divided,removed_spring_edges=self.removed_edges,
            initial_spring_edges=self.initial_edges,remaining_spring_edges=len(self.edges),
            base_connected_to_distal=connected,initial_seam_gap_mm=self.initial_seam_gap*1000,
            final_seam_gap_mm=self.final_seam_gap*1000,
            scope_note='Two Classic PSMs, spring-graph division and camera renders. Virtual blade on original gripper, no anatomical calibration, stump closure, vascular control, bleeding or ECM.')
        return report

    def capture(self):
        self.update_visual()
        target=(np.array(self.roi_center)+[0,0,.004]).tolist()
        view=p.computeViewMatrix(self.eye,target,[0,1,0])
        projection=p.computeProjectionMatrixFOV(35,800/600,.0005,1)
        pixels=p.getCameraImage(800,600,view,projection,renderer=p.ER_TINY_RENDERER)[2]
        raw=pixels.tobytes() if hasattr(pixels,'tobytes') else bytes(pixels)
        frame=Image.frombytes('RGBA',(800,600),raw).convert('RGB')
        draw=ImageDraw.Draw(frame);draw.rectangle((0,0,800,78),fill=(24,42,52))
        draw.text((12,8),'CAMARA VIRTUAL | 2 PSM | Division mecanica de un fantoma, sin validacion clinica',fill='white')
        draw.text((12,26),self.phase+' | '+self.supervisor.state,fill=(160,230,190))
        if hasattr(self,'normal'):
            draw.text((12,44),f'Compresion agarre {self.normal:.3f} N | Contacto trabajo max {self.peak_work_force:.4f} N',fill='white')
        draw.text((12,61),f'Muelles cortados: {self.removed_edges} | A autorizar | K division | P/R pausa | S parada | C/O vista',fill='white')
        self.frames.append(frame)
        if self.divided and self.division_frame is None:self.division_frame=frame.copy()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--gui',action='store_true')
    parser.add_argument('--auto-authorize',action='store_true')
    parser.add_argument('--authorize-division',action='store_true')
    parser.add_argument('--no-grip',action='store_true')
    parser.add_argument('--yaw',type=float,default=0)
    parser.add_argument('--record',type=Path)
    parser.add_argument('--output',type=Path,default=ROOT/'results/division/latest.json')
    args=parser.parse_args()
    scene=SyntheticDivision(gui=args.gui,record=bool(args.record),no_grip=args.no_grip,
        authorize_division=args.authorize_division,scenario=Scenario(yaw_deg=args.yaw))
    try:
        try:report=scene.run(args.auto_authorize)
        except p.error:
            if p.isConnected(scene.client):raise
            report={'success':False,'state':'GUI_CLOSED','stop_reason':'window_closed'}
        if args.record and p.isConnected(scene.client):
            scene.capture();scene.frames.extend([scene.frames[-1]]*8)
            args.record.parent.mkdir(parents=True,exist_ok=True)
            scene.frames[0].save(args.record,save_all=True,append_images=scene.frames[1:],duration=100,loop=0)
            scene.frames[-1].save(args.record.with_suffix('.png'))
            if scene.division_frame:scene.division_frame.save(args.record.with_name(args.record.stem+'-division.png'))
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(json.dumps(report,indent=2,allow_nan=False),encoding='utf-8')
        print(json.dumps({k:report.get(k) for k in ('success','state','stop_reason','divided','removed_spring_edges',
                         'base_connected_to_distal','initial_seam_gap_mm','final_seam_gap_mm','wall_seconds')},indent=2),flush=True)
    finally:
        if p.isConnected(scene.client):p.disconnect(scene.client)
    return 0 if report.get('success') or report.get('stop_reason') in ('operator_stop','window_closed') else 1

if __name__=='__main__':raise SystemExit(main())
