"""Frozen full regression matrix for the derived PSM shaft model."""
import argparse,hashlib,json,random,sys
from dataclasses import asdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
import pybullet as p
from shaft_workspace import ShaftWorkspace
from contact_stable_division import TissueConfig,Scenario
from validate_workspace_v2 import NAMES as PREVIOUS_NAMES,check
OUT=ROOT/'results/workspace-v3'
NAMES=tuple(PREVIOUS_NAMES)+(
    'src/shaft_workspace.py','assets/psm_shaft/psm.urdf','assets/psm_shaft/PROVENANCE.json','scripts/validate_workspace_v3.py')
def hashes():return {n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in NAMES}

class MatrixScene(ShaftWorkspace):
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
    old=json.loads((ROOT/'results/workspace-v2/manifest.json').read_text(encoding='utf-8'));cases=[]
    for spec in old['cases']:
        cases.append({**spec,'name':'v2-'+spec['name'],'group':'controls' if spec['group']=='controls' else 'regression'})
    rng=random.Random(508219)
    for i in range(6):
        cfg=TissueConfig(length_m=rng.uniform(.0285,.0315),radius_m=rng.uniform(.002375,.002625),
            mass_kg=rng.uniform(.00095,.00105),spring_n_per_m=rng.uniform(1.65,1.95))
        s=Scenario(yaw_deg=rng.uniform(-24,24),translate_x_m=rng.uniform(-.0007,.0007),translate_y_m=rng.uniform(-.0007,.0007),
            target_along_m=rng.uniform(-.001,.001),target_across_m=rng.uniform(-.0003,.0003))
        cases.append({'name':f'new-{i+1:02d}','group':'new','config':asdict(cfg),'scenario':asdict(s),'parameters':{},'expectation':'exposure'})
    return {'sources':hashes(),'seed':508219,'cases':cases,'note':'All 14 observed positive geometries are regressions; four controls and six fresh independent cases. Derived engineering collision model, no clinical validation.'}

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--freeze',action='store_true');parser.add_argument('--shard',type=int,choices=(0,1,2));args=parser.parse_args()
    OUT.mkdir(exist_ok=True);path=OUT/'manifest.json'
    if args.freeze:
        if path.exists():raise SystemExit('Preserve frozen manifest')
        path.write_text(json.dumps(freeze(),indent=2),encoding='utf-8');print('Frozen 24 cases');return
    manifest=json.loads(path.read_text(encoding='utf-8'));assert hashes()==manifest['sources']
    for i,spec in enumerate(manifest['cases']):
        if args.shard is not None and i%3!=args.shard:continue
        report_path=OUT/(spec['name']+'.json')
        if report_path.exists():
            r=json.loads(report_path.read_text(encoding='utf-8'));assert r['sources']==manifest['sources'] and r['validation_spec']==spec
            continue
        print('START '+spec['name'],flush=True)
        scene=MatrixScene(TissueConfig(**spec['config']),scenario=Scenario(**spec['scenario']),**spec['parameters'])
        try:
            r=scene.run(spec['expectation']!='wait');assert hashes()==manifest['sources']
            passed=check(r,spec)
            if spec['expectation']=='occlusion':passed=bool(passed and r['stop_reason'] in ('no_feasible_gentle_exposure','gentle_exposure_budget'))
            r.update(sources=manifest['sources'],validation_spec=spec,validation_passed=passed)
            report_path.write_text(json.dumps(r,indent=2,allow_nan=False),encoding='utf-8')
            print(spec['name']+': '+str(passed)+' / '+str(r['stop_reason']),flush=True)
        finally:
            if p.isConnected(scene.client):p.disconnect(scene.client)

if __name__=='__main__':main()
