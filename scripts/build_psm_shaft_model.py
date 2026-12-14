"""Derive a PSM collision model without modifying the pinned vendor assets."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
source=ROOT/'assets/dvrk_psm/psm.urdf';out=ROOT/'assets/psm_shaft';out.mkdir(exist_ok=True)
text=source.read_text(encoding='utf-8').replace('filename="meshes/','filename="../dvrk_psm/meshes/')
start=text.index('<link name="psm_tool_roll_link">');end=text.index('</link>',start)
extra='''
        <!-- Engineering collision extension; dimensions are not calibrated hardware. -->
        <collision>
            <origin xyz="0 0 -0.13" rpy="0 0 0"/>
            <geometry><cylinder radius="0.0025" length="0.26"/></geometry>
        </collision>
'''
text=text[:end]+extra+text[end:]
target=out/'psm.urdf';target.write_text(text,encoding='utf-8',newline='\n')
(out/'PROVENANCE.json').write_text(json.dumps({'upstream_provenance':'../dvrk_psm/PROVENANCE.json',
    'upstream_urdf_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
    'derived_urdf_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),
    'change':'Additional tool-roll collision cylinder, radius 2.5 mm, length 260 mm, local Z -130 mm. Existing meshes, mass, inertia and joint limits retained.',
    'limitation':'Engineering collision surrogate, not calibrated dimensions or inertial validation; no claim of full patient-side cart collision coverage.',
    'license':'Same upstream license; see ../dvrk_psm/LICENSE.SurRoL and PROVENANCE.json'},indent=2),encoding='utf-8')
print(target)
