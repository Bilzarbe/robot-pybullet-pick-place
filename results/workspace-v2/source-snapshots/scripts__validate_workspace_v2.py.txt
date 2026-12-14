"""Frozen grasp/access matrix with geometry, mass, stiffness and optical faults."""
import argparse,hashlib,json,random,sys
from dataclasses import asdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
import pybullet as p
from observed_grasp_workspace import ObservedGraspWorkspace
from contact_stable_division import TissueConfig,Scenario
from validate_operative_v4 import SOURCE_NAMES
OUT=ROOT/'results/workspace-v2'
NAMES=tuple('src/'+n for n in SOURCE_NAMES if n not in ('bridge_division.py','supervised_bridge.py'))+tuple('src/'+n for n in (
    'observed_grasp_workspace.py','access_refinement.py','workspace_exposure.py','workspace_mechanics.py',
    'gentle_exposure.py','port_exposure.py','access_ports.py','connected_anatomy.py'))+('scripts/validate_workspace_v2.py',)
def hashes():return {n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in NAMES}

class MatrixScene(ObservedGraspWorkspace):
    def __init__(self,*args,optical_fault=False,**kwargs):
        self.optical_fault=optical_fault;super().__init__(*args,**kwargs)

    def setup(self):
        super().setup()
        if self.optical_fault:
            from dvrk_pick_place import DvrkScene
            plate=DvrkScene.box([.02,.02,.001],[0,0,.03],[.1,.1,.1,1])
            for index in range(p.getNumBodies()):
                body=p.getBodyUniqueId(index)
                if body==plate:continue
                for link in range(-1,p.getNumJoints(body)):p.setCollisionFilterPair(plate,body,-1,link,0)

def freeze():
    cases=[]
    for name in ('frozen-yaw-0-nogrip-False-stop-None','frozen-yaw--18.0-nogrip-False-stop-None',
                 'independent-01','independent-02','independent-03','independent-04'):
        r=json.loads((ROOT/'results/workspace-development'/(name+'.json')).read_text(encoding='utf-8'))
        cases.append({'name':'reg-'+name,'group':'regression','config':r['config'],'scenario':r['scenario'],'parameters':{},'expectation':'exposure'})
    rng=random.Random(926041)
    for i in range(8):
        cfg=TissueConfig(length_m=rng.uniform(.0285,.0315),radius_m=rng.uniform(.002375,.002625),
            mass_kg=rng.uniform(.00095,.00105),spring_n_per_m=rng.uniform(1.65,1.95))
        s=Scenario(yaw_deg=rng.uniform(-24,24),translate_x_m=rng.uniform(-.0007,.0007),
            translate_y_m=rng.uniform(-.0007,.0007),target_along_m=rng.uniform(-.001,.001),target_across_m=rng.uniform(-.0003,.0003))
        cases.append({'name':f'new-{i+1:02d}','group':'new','config':asdict(cfg),'scenario':asdict(s),'parameters':{},'expectation':'exposure'})
    for name,params,expect in [('no-grip',{'no_grip':True},'grasp_not_established'),
        ('stop',{'stop_at':2},'scripted_connected_operator_stop'),('occluded',{'optical_fault':True},'occlusion'),('no-auth',{},'wait')]:
        cases.append({'name':name,'group':'controls','config':asdict(TissueConfig()),'scenario':asdict(Scenario()),'parameters':params,'expectation':expect})
    return {'sources':hashes(),'seed':926041,'cases':cases,'note':'Known cases now regression; eight fresh geometries and four controls. State-based synthetic research, no clinical validation.'}

def check(r,spec):
    held=(r['max_stopped_command_delta']==r['working_max_stopped_command_delta']==r['max_stopped_grip_torque_delta']==r['scope_max_stopped_command_delta']==r['max_stopped_edge_count_delta']==0)
    common=held and r['total_tool_attachment_constraints']==0 and r['removed_spring_edges']==0 and r['base_connected_to_distal']
    if spec['expectation']=='exposure':return bool(common and r['exposure_success'] and r['final_bilateral_grasp'] and r['peak_scope_tissue_normal_n']<=.002)
    if spec['expectation']=='wait':return bool(common and r['state']=='WAITING_AUTHORIZATION' and r['trajectory_command_steps']==r['working_trajectory_command_steps']==0)
    if spec['expectation']=='occlusion':return bool(common and not r['exposure_success'] and r['state']=='STOPPED' and any(a.get('visible_before',1)<.2 for a in r['actions']))
    return bool(common and not r['exposure_success'] and r['stop_reason']==spec['expectation'])

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--freeze',action='store_true');parser.add_argument('--shard',type=int,choices=(0,1,2))
    args=parser.parse_args();OUT.mkdir(exist_ok=True);manifest_path=OUT/'manifest.json'
    if args.freeze:
        if manifest_path.exists():raise SystemExit('Manifest already exists')
        manifest_path.write_text(json.dumps(freeze(),indent=2),encoding='utf-8');print('Frozen 18 cases');return
    manifest=json.loads(manifest_path.read_text(encoding='utf-8'));assert hashes()==manifest['sources']
    for i,spec in enumerate(manifest['cases']):
        if args.shard is not None and i%3!=args.shard:continue
        path=OUT/(spec['name']+'.json')
        if path.exists():
            old=json.loads(path.read_text(encoding='utf-8'));assert old['sources']==manifest['sources'] and old['validation_spec']==spec
            continue
        print('START '+spec['name'],flush=True)
        scene=MatrixScene(TissueConfig(**spec['config']),scenario=Scenario(**spec['scenario']),**spec['parameters'])
        try:
            r=scene.run(spec['expectation']!='wait');assert hashes()==manifest['sources'],'Source changed during trial'
            r.update(sources=manifest['sources'],validation_spec=spec,validation_passed=check(r,spec))
            path.write_text(json.dumps(r,indent=2,allow_nan=False),encoding='utf-8')
            print(spec['name']+': '+str(r['validation_passed'])+' / '+str(r['stop_reason']),flush=True)
        finally:
            if p.isConnected(scene.client):p.disconnect(scene.client)

if __name__=='__main__':main()
