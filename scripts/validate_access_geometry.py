"""Physical aperture passage/obstruction and geometric finite-thickness guards."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
import numpy as np
import pybullet as p
from access_ports import AccessPort
out=ROOT/'results/access-geometry';out.mkdir(exist_ok=True)
path=out/'report.json'
if path.exists():raise SystemExit('Preserve existing report')
cases=[]
for name,x,expect in [('center',0,'pass'),('rim',.009,'block'),('opposite-rim',-.009,'block')]:
    client=p.connect(p.DIRECT)
    try:
        p.setTimeStep(.001);p.setGravity(0,0,-9.81)
        port=AccessPort([0,0,0])
        shape=p.createCollisionShape(p.GEOM_SPHERE,radius=.001)
        probe=p.createMultiBody(.001,shape,-1,[x,0,.008])
        peak=0.;samples=[]
        for step in range(250):
            p.stepSimulation();force=port.force_on(probe);peak=max(peak,force)
            if step%10==0:samples.append({'step':step,'z_m':p.getBasePositionAndOrientation(probe)[0][2],'normal_n':force})
        final=p.getBasePositionAndOrientation(probe)[0]
        passed=(final[2]<-.01 and peak==0) if expect=='pass' else (final[2]>0 and peak>.001)
        cases.append({'name':name,'expectation':expect,'passed':passed,'final_position_m':final,'peak_normal_n':peak,'samples':samples})
        if name=='center':
            assert port.shaft_clearance(np.array([0,0,.01]),[0,0,1])>0
            assert port.shaft_clearance(np.array([.008,0,.01]),[0,0,1])<0
            assert port.shaft_clearance(np.array([0,0,0]),[1,0,.1])<0
    finally:p.disconnect(client)
report={'mode':'DIRECT','sources':{n:hashlib.sha256((ROOT/'src'/n).read_bytes()).hexdigest() for n in ('access_ports.py',)},
    'cases':cases,'all_passed':all(c['passed'] for c in cases),
    'scope':'Rigid collar and falling sphere; not wall penetration or a calibrated trocar'}
path.write_text(json.dumps(report,indent=2),encoding='utf-8');print([(c['name'],c['passed'],c['peak_normal_n']) for c in cases])
raise SystemExit(0 if report['all_passed'] else 1)
