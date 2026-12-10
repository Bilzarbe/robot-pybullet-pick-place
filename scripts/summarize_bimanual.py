"""Verify saved reports match current controllers; no physics rerun."""
import hashlib
import ast
import json
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
out=ROOT/'results/bimanual'
groups=('regression','heldout','controls')
snapshot=out/'provenance/validated-source.py.txt'
current_source=(ROOT/'src/bimanual_exposure.py').read_bytes()
validated_source=snapshot.read_bytes()
render_original=b"            result.paste(Image.fromarray(np.asarray(pixels,dtype=np.uint8),'RGBA').convert('RGB'),(index*400,30))"
render_fixed=b"            raw = pixels.tobytes() if hasattr(pixels,'tobytes') else bytes(pixels)\n            result.paste(Image.frombytes('RGBA',(400,300),raw).convert('RGB'),(index*400,30))"
if validated_source.count(render_original)!=1:
 raise SystemExit('Unexpected validated source snapshot')
if current_source not in (validated_source,validated_source.replace(render_original,render_fixed)):
 raise SystemExit('Changes beyond the documented pixel-buffer rendering fix; rerun validation')
def without_stereo_renderer(source):
 tree=ast.parse(source)
 for node in tree.body:
  if isinstance(node,ast.ClassDef) and node.name=='BimanualExposure':
   node.body=[method for method in node.body
              if not (isinstance(method,ast.FunctionDef) and method.name=='stereo_image')]
 return ast.dump(tree,include_attributes=False)
if without_stereo_renderer(current_source)!=without_stereo_renderer(validated_source):
 raise SystemExit('Controller changed beyond the stereo renderer; rerun physics validation')
hashes={field:hashlib.sha256((ROOT/'src'/name).read_bytes()).hexdigest()
        for field,name in [('bimanual_source_sha256','bimanual_exposure.py'),
                           ('adaptive_source_sha256','adaptive_exposure.py'),
                           ('source_sha256','synthetic_appendix.py'),
                           ('dvrk_controller_sha256','dvrk_pick_place.py')]}
current_source_hash=hashes['bimanual_source_sha256']
hashes['bimanual_source_sha256']=hashlib.sha256(validated_source).hexdigest()
allowed_source_hashes={hashes['bimanual_source_sha256'],current_source_hash}
def matching_report(r):
 return (r.get('bimanual_source_sha256') in allowed_source_hashes and
         all(r.get(key)==value for key,value in hashes.items() if key!='bimanual_source_sha256'))
summary={'measured_at_utc':datetime.now(timezone.utc).isoformat(),'completed':False,
         'all_passed':False,'cases':{},'controller_hashes':hashes,
         'physics_source_snapshot':'provenance/validated-source.py.txt',
         'current_bimanual_source_sha256':current_source_hash,
         'physics_ast_identical_excluding_stereo_renderer':True,
         'scope':'Five finite geometric cases (three regression, two new) plus seven controls; no clinical validation.'}
for group in groups:
 g=json.loads((out/('summary-'+group+'.json')).read_text(encoding='utf-8'))
 if not g['completed']: raise SystemExit('Incomplete group: '+group)
 if g['source_sha256'] not in allowed_source_hashes: raise SystemExit('Stale summary: '+group)
 for name,case in g['cases'].items():
  r=json.loads((out/case['report']).read_text(encoding='utf-8'))
  if not matching_report(r) or r['bimanual_source_sha256']!=g['source_sha256']: raise SystemExit('Stale report: '+name)
  if bool(r.get('validation_passed'))!=case['passed']: raise SystemExit('Inconsistent report: '+name)
  if not case['passed']:
   # Preserve the independently observed failed positive task as a failure.
   # Verify only that its reported protective stop did freeze both commands.
   if not (name=='new-negative' and r['stop_reason']=='bimanual_grasp_lost'
           and r['state']=='STOPPED' and not r['success']
           and r['max_stopped_command_delta']==r['working_max_stopped_command_delta']==0
           and max(r['stop_tip_drift_mm'],r['working_stop_tip_drift_mm'])<.5):
    raise SystemExit('Unreviewed failed case: '+name)
  if name in summary['cases']: raise SystemExit('Duplicate case: '+name)
  summary['cases'][name]=case
if len(summary['cases']) != 12: raise SystemExit('Expected twelve cases')
gui=json.loads((out/'operator-keyboard-gui.json').read_text(encoding='utf-8'))
events=[e['state'] for e in gui['authorization']]
gui_passed=(gui['state']=='STOPPED' and gui['stop_reason']=='operator_stop'
            and matching_report(gui)
            and gui['max_stopped_command_delta']==gui['working_max_stopped_command_delta']==0
            and max(gui['stop_tip_drift_mm'],gui['working_stop_tip_drift_mm'])<.5
            and 'PAUSED' in events and events.count('RUNNING')>=2
            and bool(gui['work_samples']))
if not gui_passed: raise SystemExit('GUI stop/pause check failed or stale')
demo=json.loads((out/'demo.json').read_text(encoding='utf-8'))
if not demo['success'] or demo['bimanual_source_sha256']!=current_source_hash:
 raise SystemExit('Current source render-and-physics demonstration missing, stale or failed')
for name in ('demo.gif','demo.png','demo-stereo.png','demo-contact-stereo.png','measurements.png'):
 if not (out/name).is_file(): raise SystemExit('Missing media: '+name)
summary.update(completed=True,all_passed=all(c['passed'] for c in summary['cases'].values()),
               all_reports_verified=True,gui_pause_resume_stop_passed=True,
               current_source_render_and_physics_demo_passed=True,
               positive_tasks=sum(c['success'] for c in summary['cases'].values()),
               attempted_positive_tasks=sum(c['group']!='controls' for c in summary['cases'].values()),
               passed_stop_or_wait_controls=sum(c['group']=='controls' and c['passed'] for c in summary['cases'].values()),
               failed_positive_tasks=[name for name,c in summary['cases'].items() if c['group']!='controls' and not c['success']])
(out/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False),encoding='utf-8')
print(json.dumps(summary,indent=2))
