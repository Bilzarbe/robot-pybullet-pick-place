"""Axial roundtrip of the derived full distal PSM, preserving native joint limits.

Fixture entry is 40 mm below RCM so the native minimum insertion can clear it.
It does NOT validate pivoting at that off-RCM entry or surgical docking.
"""
import argparse,hashlib,json,os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
import pybullet as p
from access_ports import AccessPort
from access_refinement import ClearanceLeaflet
parser=argparse.ArgumentParser();parser.add_argument('--open-on-withdraw',action='store_true');parser.add_argument('--audit-hold',action='store_true');parser.add_argument('--audit-path',action='store_true');args=parser.parse_args()
OUT=ROOT/'results/psm-axial-access';OUT.mkdir(exist_ok=True)
path=OUT/('report-supervised-path.json' if args.audit_path else 'report-supervised-hold.json' if args.audit_hold else 'report-supervised.json' if args.open_on_withdraw else 'report.json')
if path.exists():raise SystemExit('Preserve existing report')
cases=[]
for name,offset in [('center',0.),('offset',.008)]:
    client=p.connect(p.DIRECT)
    try:
        p.setTimeStep(.001);p.setGravity(0,0,-9.81);p.setPhysicsEngineParameter(numSolverIterations=80)
        old=Path.cwd()
        try:
            os.chdir(ROOT);robot=p.loadURDF('assets/psm_shaft/psm.urdf',basePosition=[0,-.4864,.22],useFixedBase=True,flags=p.URDF_MAINTAIN_LINK_ORDER)
        finally:os.chdir(old)
        joints=[i for i in range(p.getNumJoints(robot)) if p.getJointInfo(robot,i)[2]!=p.JOINT_FIXED]
        for i in joints:p.resetJointState(robot,i,0)
        entry=[offset,0,.18];port=AccessPort(entry);valve=ClearanceLeaflet(entry)
        samples=[];peak=0.;peak_wall=0.;peak_valve=0.;stopped=False;commands=[0.]*len(joints);held=None;delta=0.;minimum=1.;minimum_clearance=1.
        phases=('insert','open-valve','withdraw','hold') if args.open_on_withdraw else ('insert','withdraw','hold')
        for phase in phases:
            count=6000 if phase in ('insert','withdraw') else 1000 if phase=='open-valve' else 500
            for step in range(count):
                if not stopped:
                    q=.10*min(1.,step/5999) if phase=='insert' else .10*(1-step/5999) if phase=='withdraw' else .10 if phase=='open-valve' else 0.
                    values={i:0. for i in joints};values[2]=q;commands=[values[i] for i in joints]
                p.setJointMotorControlArray(robot,joints,p.POSITION_CONTROL,targetPositions=commands,
                    forces=[100 if i<3 or i>7 else .001 if i in (6,7) else 2 for i in joints],positionGains=[.2]*len(joints),velocityGains=[1]*len(joints))
                if args.open_on_withdraw and phase!='insert':
                    p.setJointMotorControlArray(valve.body,[0,1],p.POSITION_CONTROL,targetPositions=[1.57,-1.57],
                        forces=[.000001]*2,positionGains=[.05]*2,velocityGains=[1]*2)
                else:valve.drive()
                p.stepSimulation()
                wall=port.force_on(robot);leaf=sum(c[9] for c in p.getContactPoints(robot,valve.body))
                peak_wall=max(peak_wall,wall);peak_valve=max(peak_valve,leaf);peak=max(peak,wall+leaf)
                minimum=min(minimum,p.getLinkState(robot,8)[4][2])
                if args.audit_path:
                    import numpy as np
                    roll=p.getLinkState(robot,3,computeForwardKinematics=True)
                    axis=np.array(p.getMatrixFromQuaternion(roll[5])).reshape(3,3)[:,2]
                    minimum_clearance=min(minimum_clearance,port.shaft_clearance(np.array(roll[4]),axis))
                if not stopped and wall+leaf>.08:stopped=True;held=commands[:]
                if stopped:delta=max(delta,max(abs(a-b) for a,b in zip(commands,held)))
                if step%100==0:samples.append({'phase':phase,'step':step,'tip_z_m':p.getLinkState(robot,8)[4][2],
                    'tip_m':list(p.getLinkState(robot,8)[4]),'insertion_q_m':p.getJointState(robot,2)[0],'wall_normal_n':wall,'valve_normal_n':leaf,'stopped':stopped})
                if stopped and step>300:break
            if stopped:break
        hold_steps=0
        if stopped and args.audit_hold:
            for _ in range(250):
                p.setJointMotorControlArray(robot,joints,p.POSITION_CONTROL,targetPositions=commands,
                    forces=[100 if i<3 or i>7 else .001 if i in (6,7) else 2 for i in joints],positionGains=[.2]*len(joints),velocityGains=[1]*len(joints))
                valve.drive();p.stepSimulation();hold_steps+=1
                peak_wall=max(peak_wall,port.force_on(robot))
                peak_valve=max(peak_valve,sum(c[9] for c in p.getContactPoints(robot,valve.body)))
                delta=max(delta,max(abs(a-b) for a,b in zip(commands,held)))
        final_min=min(p.getAABB(robot,i)[0][2] for i in (3,4,6,7))
        q_actual=p.getJointState(robot,2)[0]
        passed=(not stopped and minimum<(.16 if args.open_on_withdraw else .10) and final_min>.19 and -.0001<=q_actual<=.2401) if name=='center' else (stopped and peak_wall>.001 and delta==0)
        if args.audit_path and name=='center':passed=passed and minimum_clearance>=0
        cases.append({'name':name,'passed':passed,'stopped':stopped,'peak_wall_normal_n':peak_wall,'peak_valve_normal_n':peak_valve,
            'minimum_tip_z_m':minimum,'minimum_shaft_clearance_mm':minimum_clearance*1000 if args.audit_path else None,'final_minimum_collision_z_m':final_min,'final_insertion_q_m':q_actual,'stopped_command_delta':delta,'stopped_hold_steps':hold_steps,'samples':samples})
    finally:p.disconnect(client)
report={'cases':cases,'all_passed':all(c['passed'] for c in cases),'supervised_valve_opening':args.open_on_withdraw,
    'fixture_script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    'urdf_sha256':hashlib.sha256((ROOT/'assets/psm_shaft/psm.urdf').read_bytes()).hexdigest(),
    'scope':'Actual PSM roll/wrist/jaws with added shaft collision; axial entry fixture 40 mm below native RCM. No pivot/docking, anatomical or clinical validation.'}
path.write_text(json.dumps(report,indent=2),encoding='utf-8');print([(c['name'],c['passed'],c['peak_wall_normal_n'],c['final_minimum_collision_z_m']) for c in cases])
