"""Physical access roundtrips and fault-injected scope contacts, DIRECT only."""
import argparse,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
import numpy as np
import pybullet as p
from access_ports import AccessPort
from workspace_mechanics import LeafletValve
from access_refinement import ClearanceLeaflet
from observed_grasp_workspace import ObservedGraspWorkspace
parser=argparse.ArgumentParser();parser.add_argument('mode',choices=('insertion','tissue','instrument'))
parser.add_argument('--near-tool',action='store_true');parser.add_argument('--shaft',action='store_true');args=parser.parse_args()
OUT=ROOT/'results/access-roundtrip';OUT.mkdir(exist_ok=True);path=OUT/('housing-'+args.mode+('-near-tool' if args.near_tool else '')+('-shaft' if args.shaft else '')+'.json')
if path.exists():raise SystemExit('Preserve existing report')
if args.mode=='insertion':
    cases=[]
    for name,x,radius in [('center',0,.0025),('near-edge',.002,.0025),('outside',.008,.0025),('oversize',0,.007)]:
        client=p.connect(p.DIRECT)
        try:
            p.setTimeStep(.001);p.setGravity(0,0,0)
            port=AccessPort([0,0,0]);valve=ClearanceLeaflet([0,0,0])
            shape=p.createCollisionShape(p.GEOM_CYLINDER,radius=radius,height=.012)
            probe=p.createMultiBody(0,-1,-1,[x,0,.025],linkMasses=[.001],linkCollisionShapeIndices=[shape],
                linkVisualShapeIndices=[-1],linkPositions=[[0,0,0]],linkOrientations=[[0,0,0,1]],
                linkInertialFramePositions=[[0,0,0]],linkInertialFrameOrientations=[[0,0,0,1]],
                linkParentIndices=[0],linkJointTypes=[p.JOINT_PRISMATIC],linkJointAxis=[[0,0,-1]])
            peak_force=0.;peak_angle=0.;lowest=1.;samples=[]
            for phase,target in [('insert',.05),('withdraw',0.)]:
                for step in range(3000):
                    valve.drive();p.setJointMotorControl2(probe,0,p.POSITION_CONTROL,targetPosition=target,
                        force=.03,maxVelocity=.03,positionGain=.02,velocityGain=1)
                    p.stepSimulation();z=p.getLinkState(probe,0)[4][2];lowest=min(lowest,z)
                    force=port.force_on(probe)+sum(c[9] for c in p.getContactPoints(probe,valve.body))
                    peak_force=max(peak_force,force);peak_angle=max(peak_angle,max(abs(a) for a in valve.angles()))
                    if step%100==0:samples.append({'phase':phase,'step':step,'z_m':z,'normal_n':force,'valve_angles':valve.angles()})
            end=p.getLinkState(probe,0)[4][2]
            passed=(lowest<-.015 and end>.02 and peak_angle>.1) if name in ('center','near-edge') else lowest>0
            cases.append({'name':name,'passed':bool(passed),'minimum_z_m':lowest,'final_z_m':end,
                'peak_force_n':peak_force,'peak_valve_angle_rad':peak_angle,'samples':samples})
        finally:p.disconnect(client)
    report={'cases':cases,'all_passed':all(t['passed'] for t in cases),'scope':'Actuated cylindrical probe, not full PSM insertion or leak validation'}
else:
    if args.shaft:
        from shaft_workspace import ShaftWorkspace
        scene=ShaftWorkspace()
    else:scene=ObservedGraspWorkspace()
    try:
        scene.setup()
        if args.mode=='tissue':
            position=np.array(scene.scope.eye())+scene.scope.forward()*.012
            shape=p.createCollisionShape(p.GEOM_SPHERE,radius=.002)
            tissue_proxy=p.createMultiBody(0,shape,-1,position)
            scene.ribbon_nodes.append(tissue_proxy)  # Test-only fixed proxy, before authorization.
            goal=np.array(scene.scope.eye())+scene.scope.forward()*.03
            expected='camera_tissue_contact'
        else:
            state=p.getLinkState(scene.worker.robot,3,computeForwardKinematics=True)
            axis=np.array(p.getMatrixFromQuaternion(state[5])).reshape(3,3)[:,2]
            goal=np.array(state[4]) if args.near_tool else np.array(state[4])+(.12-state[4][2])/axis[2]*axis
            expected='camera_instrument_contact'
        scene.supervisor.authorize('scripted_scope_contact_fault',scene.steps);scene.scope.request(goal)
        for _ in range(3000):
            if scene.supervisor.state=='STOPPED':break
            scene.advance(1)
        scene.advance(250)
        report={'mode':'DIRECT','expected':expected,'state':scene.supervisor.state,'stop_reason':scene.supervisor.reason,
            'passed':scene.supervisor.reason==expected,'scope_command_delta':scene.scope_stopped_delta,
            'first_arm_command_delta':scene.max_stopped_command_delta,'second_arm_command_delta':scene.second_stopped_delta,
            'peak_scope_tissue_normal_n':scene.peak_scope_tissue_force,'samples':scene.workspace_samples,
            'scope':'Explicit collision fault, no task success; tissue proxy exists only for this control'}
    finally:
        if p.isConnected(scene.client):p.disconnect(scene.client)
report['source_hashes']={n:hashlib.sha256((ROOT/'src'/n).read_bytes()).hexdigest() for n in ('observed_grasp_workspace.py','access_refinement.py','workspace_exposure.py','workspace_mechanics.py','access_ports.py')}
if args.shaft:
    report['shaft_model_sha256']=hashlib.sha256((ROOT/'assets/psm_shaft/psm.urdf').read_bytes()).hexdigest()
path.write_text(json.dumps(report,indent=2,allow_nan=False),encoding='utf-8');print({k:v for k,v in report.items() if k not in ('cases','samples','source_hashes')})
if args.mode=='insertion':print([(c['name'],c['passed'],c['minimum_z_m']) for c in report['cases']])
