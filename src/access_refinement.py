"""Clearance-aware leaflet surrogate and rate-limited camera commands."""
import numpy as np
import pybullet as p
from workspace_mechanics import LeafletValve,MechanicalScope


class ClearanceLeaflet(LeafletValve):
    def __init__(self,entry,radius=.006,initial_open=False):
        # Raise the hinge housing so the full downward leaf sweep clears the
        # rigid collar. Moving hinges inward had blocked off-center probes.
        hinge=radius;width=radius
        shapes=[p.createCollisionShape(p.GEOM_BOX,halfExtents=[hinge/2,width,.0003],
            collisionFramePosition=[sign*hinge/2,0,0]) for sign in (1,-1)]
        self.body=p.createMultiBody(0,-1,-1,np.array(entry)+[0,0,radius+.003],linkMasses=[.00001]*2,
            linkCollisionShapeIndices=shapes,linkVisualShapeIndices=[-1,-1],
            linkPositions=[[-hinge,0,0],[hinge,0,0]],linkOrientations=[[0,0,0,1]]*2,
            linkInertialFramePositions=[[hinge/2,0,0],[-hinge/2,0,0]],linkInertialFrameOrientations=[[0,0,0,1]]*2,
            linkParentIndices=[0,0],linkJointTypes=[p.JOINT_REVOLUTE]*2,linkJointAxis=[[0,1,0]]*2)
        if initial_open:
            p.resetJointState(self.body,0,np.pi/2);p.resetJointState(self.body,1,-np.pi/2)
        self.drive()


class SmoothScope(MechanicalScope):
    def request(self,point):
        if self.stopped:return False
        self.goal=self.solve(point);return True

    def drive(self):
        if hasattr(self,'goal') and not self.stopped:
            delta=np.array(self.goal)-self.commands
            self.commands=(np.array(self.commands)+np.clip(delta,[-.0005,-.0005,-.0001],[.0005,.0005,.0001])).tolist()
        super().drive()
