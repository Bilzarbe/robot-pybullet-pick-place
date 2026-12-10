"""Record an actual frozen regression case, including the formerly blocked −18°."""
import argparse,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
import pybullet as p
from contact_stable_division import ContactStableDivision,Scenario,TissueConfig
parser=argparse.ArgumentParser();parser.add_argument('--case',default='plus12');args=parser.parse_args()
out=ROOT/'results/operative-v3'
manifest=json.loads((out/'manifest-regression.json').read_text(encoding='utf-8'))
selected=[c for c in manifest['cases'] if c['name']==args.case and c['scene']=='division']
if len(selected)!=1:parser.error('Select a division case from the frozen regression manifest')
for name,digest in manifest['sources'].items():
 if hashlib.sha256((ROOT/'src'/name).read_bytes()).hexdigest()!=digest:raise SystemExit('Stale manifest: '+name)
case=selected[0]
scene=ContactStableDivision(TissueConfig(**case['config']),scenario=Scenario(**case['scenario']),
    authorize_division=True,record=True,**case['parameters'])
try:
 report=scene.run(True);scene.capture();scene.frames.extend([scene.frames[-1]]*8)
 scene.frames[0].save(out/'demo.gif',save_all=True,append_images=scene.frames[1:],duration=100,loop=0)
 scene.frames[-1].save(out/'demo.png')
 if scene.division_frame:scene.division_frame.save(out/'demo-division.png')
 report.update(recorded_regression_case=args.case,sources=manifest['sources'],
    rendering='CPU TinyRenderer, virtual camera following the active geometric target; annotations use simulator state, not image perception; 100 ms simulated frame period.')
 (out/'demo.json').write_text(json.dumps(report,indent=2,allow_nan=False),encoding='utf-8')
 print({key:report[key] for key in ('success','state','stop_reason','removed_spring_edges','wall_seconds')},flush=True)
finally:
 if scene.planner is not None and p.isConnected(scene.planner):p.disconnect(scene.planner)
 if p.isConnected(scene.client):p.disconnect(scene.client)
raise SystemExit(0 if report['success'] else 1)
