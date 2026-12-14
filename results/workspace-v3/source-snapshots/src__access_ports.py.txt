"""Rigid polygonal access collars and measured shaft clearance, SI units.

Engineering access benchmark: no wall penetration, valves or insufflation.
"""
import math
import numpy as np
import pybullet as p


class AccessPort:
    def __init__(self,center,bore_radius=.006,outer_radius=.015,thickness=.004):
        self.center=np.array(center,dtype=float)
        self.radius=bore_radius;self.thickness=thickness;self.bodies=[]
        if not (0<bore_radius<outer_radius and thickness>0):raise ValueError('Invalid port dimensions')
        # Sixteen solid wall segments: the inner faces define the aperture.
        radial=(outer_radius-bore_radius)/2
        for angle in np.linspace(0,2*math.pi,16,endpoint=False):
            half=[radial,outer_radius*math.tan(math.pi/16),thickness/2]
            shape=p.createCollisionShape(p.GEOM_BOX,halfExtents=half)
            visual=p.createVisualShape(p.GEOM_BOX,halfExtents=half,rgbaColor=[.3,.55,.65,1])
            pos=self.center+(bore_radius+radial)*np.array([math.cos(angle),math.sin(angle),0])
            self.bodies.append(p.createMultiBody(0,shape,visual,pos,
                p.getQuaternionFromEuler([0,0,angle])))

    def shaft_clearance(self,point,axis,shaft_radius=.0025):
        axis=np.array(axis,dtype=float);axis/=max(np.linalg.norm(axis),1e-12)
        cosine=abs(float(axis[2]))
        if cosine<1e-6:return -float(np.linalg.norm(self.center-point))-self.radius
        intersection=np.array(point)+(self.center[2]-point[2])/axis[2]*axis
        offset=float(np.linalg.norm((intersection-self.center)[:2]))
        slope=float(np.linalg.norm(axis[:2]))/cosine
        # Conservative circular clearance inside all polygonal inner faces.
        return self.radius-offset-shaft_radius/cosine-self.thickness/2*slope

    def force_on(self,robot):
        return sum(c[9] for body in self.bodies for c in p.getContactPoints(robot,body) if c[9]>0)
