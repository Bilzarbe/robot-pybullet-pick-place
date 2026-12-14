"""Record Bullet-computed inertia differences without claiming calibration."""
import hashlib,json,os
from pathlib import Path
import pybullet as p
ROOT=Path(__file__).resolve().parents[1];out=ROOT/'results/psm-axial-access/dynamics.json'
if out.exists():raise SystemExit('Preserve audit')
client=p.connect(p.DIRECT);rows=[];old=Path.cwd()
try:
    os.chdir(ROOT)
    for path in ('assets/dvrk_psm/psm.urdf','assets/psm_shaft/psm.urdf'):
        body=p.loadURDF(path,useFixedBase=True,flags=p.URDF_MAINTAIN_LINK_ORDER)
        info=p.getDynamicsInfo(body,3)
        rows.append({'model':path,'sha256':hashlib.sha256((ROOT/path).read_bytes()).hexdigest(),
            'mass_kg':info[0],'computed_local_inertia_kg_m2':info[2],'link3_collision_aabb_m':p.getAABB(body,3)})
        p.removeBody(body)
finally:os.chdir(old);p.disconnect(client)
out.write_text(json.dumps({'models':rows,'note':'Declared URDF mass/inertia retained, but collision-derived Bullet inertia can change. No hardware calibration.'},indent=2),encoding='utf-8')
print(rows)
