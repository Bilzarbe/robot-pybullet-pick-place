"""Physical component checks, not integration or clinical validation."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
import numpy as np
import pybullet as p
from workspace_mechanics import RigidCavity,LeafletValve,MechanicalScope
OUT=ROOT/'results/workspace-components';OUT.mkdir(exist_ok=True)
path=OUT/'report.json'
if path.exists():raise SystemExit('Preserve report')
cases=[]
for x in (0.,.03):
    c=p.connect(p.DIRECT)
    try:
        p.setTimeStep(.001);p.setGravity(0,0,-9.81)
        cavity=RigidCavity([[0,0,.02]],z=.02)
        shape=p.createCollisionShape(p.GEOM_SPHERE,radius=.001)
        body=p.createMultiBody(.001,shape,-1,[x,0,.035]);minimum=1.;peak=0.
        for _ in range(250):
            p.stepSimulation();minimum=min(minimum,p.getBasePositionAndOrientation(body)[0][2])
            peak=max(peak,sum(t[9] for t in p.getContactPoints(bodyA=body)))
        passed=minimum<.01 if x==0 else minimum>.02
        cases.append({'name':'roof-aperture' if x==0 else 'roof-obstruction','passed':passed,'minimum_z_m':minimum,'peak_normal_n':peak})
    finally:p.disconnect(c)
c=p.connect(p.DIRECT)
try:
    p.setTimeStep(.001);p.setGravity(0,0,-9.81)
    valve=LeafletValve([0,0,0]);shape=p.createCollisionShape(p.GEOM_SPHERE,radius=.001)
    probe=p.createMultiBody(.001,shape,-1,[.001,0,.02]);peak_angle=0.;peak_force=0.
    for _ in range(1000):
        valve.drive();p.stepSimulation();peak_angle=max(peak_angle,max(abs(a) for a in valve.angles()))
        peak_force=max(peak_force,sum(t[9] for t in p.getContactPoints(probe,valve.body)))
    z=p.getBasePositionAndOrientation(probe)[0][2]
    cases.append({'name':'leaflet-displacement-and-passage','passed':bool(peak_angle>.1 and z<-.005 and peak_force>0),
        'peak_angle_rad':peak_angle,'peak_contact_n':peak_force,'final_probe_z_m':z,'final_leaflet_angles_rad':valve.angles()})
finally:p.disconnect(c)
c=p.connect(p.DIRECT)
try:
    p.setTimeStep(.001);p.setGravity(0,0,0)
    scope=MechanicalScope([0,0,.22],[0,0,.08]);goal=[-.005,.004,.07];scope.request(goal)
    for _ in range(1000):scope.drive();p.stepSimulation()
    error=float(np.linalg.norm(np.array(scope.eye())-goal));scope.stop();held=scope.commands[:]
    rejected=not scope.request([0,0,.08])
    for _ in range(250):scope.drive();p.stepSimulation()
    cases.append({'name':'motorized-scope-target-and-stop','passed':bool(error<.0005 and rejected and scope.commands==held),
        'tip_error_mm':error*1000,'command_delta_after_stop':float(max(abs(a-b) for a,b in zip(held,scope.commands))),
        'measured_eye_m':scope.eye(),'forward':scope.forward().tolist()})
    try:scope.solve([.2,0,.21]);outside=False
    except ValueError:outside=True
    cases.append({'name':'scope-outside-workspace','passed':outside})
finally:p.disconnect(c)
report={'source_sha256':hashlib.sha256((ROOT/'src/workspace_mechanics.py').read_bytes()).hexdigest(),
    'cases':cases,'all_passed':all(t['passed'] for t in cases),'scope':'Rigid engineered cavity, leaflet and motorized scope surrogate; no clinical calibration or dVRK ECM model'}
path.write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report,indent=2))
