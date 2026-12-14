"""Rigid cavity, hinged leaflet surrogate and motorized scope research fixture.

Original engineering geometry; not anatomical calibration or a dVRK ECM model.
"""
import math
import numpy as np
import pybullet as p


def box(half,position,color):
    shape=p.createCollisionShape(p.GEOM_BOX,halfExtents=half)
    visual=p.createVisualShape(p.GEOM_BOX,halfExtents=half,rgbaColor=color)
    return p.createMultiBody(0,shape,visual,position)


class RigidCavity:
    def __init__(self,entries,z=.22):
        # Partition a continuous roof into rectangles around square apertures.
        # Access collars cover aperture corners and define the final bore.
        self.bodies=[];self.entries=[np.array(e) for e in entries]
        xs=sorted(set([-.1,.1]+[float(e[0])+d for e in entries for d in (-.006,.006)]))
        ys=sorted(set([-.08,.08]+[float(e[1])+d for e in entries for d in (-.006,.006)]))
        for a,b in zip(xs,xs[1:]):
            for c,d in zip(ys,ys[1:]):
                x,y=(a+b)/2,(c+d)/2
                if any(abs(x-e[0])<.006 and abs(y-e[1])<.006 for e in entries):continue
                self.bodies.append(box([(b-a)/2,(d-c)/2,.002],[x,y,z],[.65,.43,.38,1]))
        self.bodies.extend([box([.002,.08,.11],[x,0,.11],[.65,.43,.38,1]) for x in (-.102,.102)])
        self.bodies.extend([box([.1,.002,.11],[0,y,.11],[.65,.43,.38,1]) for y in (-.082,.082)])
        self.bodies.append(box([.1,.08,.002],[0,0,-.004],[.65,.43,.38,1]))


class LeafletValve:
    def __init__(self,entry,radius=.006,initial_open=False):
        shapes=[p.createCollisionShape(p.GEOM_BOX,halfExtents=[radius/2,radius,.0003],
            collisionFramePosition=[sign*radius/2,0,0]) for sign in (1,-1)]
        self.body=p.createMultiBody(0,-1,-1,np.array(entry)+[0,0,.003],
            linkMasses=[.00001]*2,linkCollisionShapeIndices=shapes,linkVisualShapeIndices=[-1,-1],
            linkPositions=[[-radius,0,0],[radius,0,0]],linkOrientations=[[0,0,0,1]]*2,
            linkInertialFramePositions=[[radius/2,0,0],[-radius/2,0,0]],linkInertialFrameOrientations=[[0,0,0,1]]*2,
            linkParentIndices=[0,0],linkJointTypes=[p.JOINT_REVOLUTE]*2,linkJointAxis=[[0,1,0]]*2)
        if initial_open:
            p.resetJointState(self.body,0,math.pi/2);p.resetJointState(self.body,1,-math.pi/2)
        self.drive()

    def drive(self):
        p.setJointMotorControlArray(self.body,[0,1],p.POSITION_CONTROL,targetPositions=[0,0],
            forces=[.000001]*2,positionGains=[.05]*2,velocityGains=[1]*2)

    def angles(self):return [p.getJointState(self.body,i)[0] for i in (0,1)]


class MechanicalScope:
    def __init__(self,entry,initial_target):
        self.entry=np.array(entry,dtype=float)
        shape=p.createCollisionShape(p.GEOM_CYLINDER,radius=.0025,height=.20,
            collisionFramePosition=[0,0,.10])
        visual=p.createVisualShape(p.GEOM_CYLINDER,radius=.0025,length=.20,
            visualFramePosition=[0,0,.10],rgbaColor=[.2,.3,.4,1])
        self.body=p.createMultiBody(0,-1,-1,self.entry,linkMasses=[.01,.01,.01],
            linkCollisionShapeIndices=[-1,-1,shape],linkVisualShapeIndices=[-1,-1,visual],
            linkPositions=[[0,0,0]]*3,linkOrientations=[[0,0,0,1]]*3,
            linkInertialFramePositions=[[0,0,0],[0,0,0],[0,0,.1]],linkInertialFrameOrientations=[[0,0,0,1]]*3,
            linkParentIndices=[0,1,2],linkJointTypes=[p.JOINT_REVOLUTE,p.JOINT_REVOLUTE,p.JOINT_PRISMATIC],
            linkJointAxis=[[0,1,0],[1,0,0],[0,0,-1]])
        self.commands=self.solve(initial_target)
        for i,q in enumerate(self.commands):p.resetJointState(self.body,i,q)
        self.stopped=False;self.drive()

    def solve(self,point):
        delta=np.array(point)-self.entry;distance=float(np.linalg.norm(delta))
        if distance==0:raise ValueError('Scope target equals entry')
        direction=delta/distance
        q=[math.atan2(-direction[0],-direction[2]),math.asin(float(direction[1])),distance]
        if not (.04<=distance<=.20 and max(abs(q[0]),abs(q[1]))<=math.radians(20)):
            raise ValueError('Outside scope joint limits')
        return q

    def request(self,point):
        if self.stopped:return False
        self.commands=self.solve(point);return True

    def stop(self):self.stopped=True

    def drive(self):
        p.setJointMotorControlArray(self.body,[0,1,2],p.POSITION_CONTROL,targetPositions=self.commands,
            forces=[.02,.02,1.],positionGains=[.05]*3,velocityGains=[1]*3)

    def eye(self):return list(p.getLinkState(self.body,2,computeForwardKinematics=True)[4])

    def forward(self):
        return -np.array(p.getMatrixFromQuaternion(p.getLinkState(self.body,2)[5])).reshape(3,3)[:,2]
