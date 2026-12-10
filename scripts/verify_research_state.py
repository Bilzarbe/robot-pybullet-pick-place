"""Verify saved research evidence without converting failed tasks into passes."""
from datetime import datetime,timezone
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(path):return json.loads(path.read_text(encoding='utf-8'))
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
groups=[('bimanual-v2','summary-reference.json',12),('bimanual-v2','summary-new.json',8),
        ('planned-v1','summary-reference.json',6),('planned-v1','summary-new.json',6),
        ('division','summary.json',9)]
result={'verified_at_utc':datetime.now(timezone.utc).isoformat(),'integrity_verified':False,
        'all_tasks_passed':False,'sections':{},'note':'Distinct controllers and ranges; no aggregate surgical success rate.'}
count=0
for folder,name,expected in groups:
 base=ROOT/'results'/folder;s=read(base/name)
 assert s['completed'] and s['expected_cases']==len(s['cases'])==expected,(folder,name,'incomplete')
 for source,digest in s['sources'].items():assert sha(ROOT/'src'/source)==digest,(folder,source,'stale source')
 successful=attempted=controls=controls_ok=0
 failed=[]
 for case,entry in s['cases'].items():
  r=read(base/entry['report'])
  assert r['sources']==s['sources'],(folder,case,'source mismatch')
  assert r['success']==entry['success'] and r['validation_passed']==entry['passed'],(folder,case,'summary mismatch')
  assert r['total_tool_attachment_constraints']==0,(folder,case,'tool attachment')
  control=not entry.get('expected_success',True) if folder=='division' else entry['group']=='control'
  if control:controls+=1;controls_ok+=int(entry['passed'])
  else:
   attempted+=1;successful+=int(r['success'])
   if not r['success']:failed.append({'case':case,'reason':r['stop_reason']})
  if r['state']=='STOPPED':
   assert r['max_stopped_command_delta']==r['working_max_stopped_command_delta']==0,(folder,case,'changed stop commands')
   assert r['max_stopped_grip_torque_delta']==0,(folder,case,'changed stop effort')
  if folder=='division':
   if control:assert not r['divided'] and r['removed_spring_edges']==0 and r['base_connected_to_distal'],case
   if r['success']:
    assert r['divided'] and not r['base_connected_to_distal'] and r['removed_spring_edges']==40,case
    assert r['final_seam_gap_mm']-r['initial_seam_gap_mm']>2,case
    assert all(e['tip_to_seam_mm']<=1.5 and e['farthest_removed_link_midpoint_mm']<=3.5 for e in r['division_events']),case
  count+=1
 assert s['all_passed']==all(e['passed'] for e in s['cases'].values()),(folder,name,'hidden failures')
 result['sections'][folder+'/'+name]={'completed':True,'successful_positive_tasks':successful,
   'attempted_positive_tasks':attempted,'passed_controls':controls_ok,'controls':controls,
   'all_expectations_passed':s['all_passed'],'failed_positive_tasks':failed}
minus=read(ROOT/'results/bimanual-v2/minus18-repaired.json')
assert minus['success'] and minus['extra_hold_s']==2.5 and minus['final_bilateral_grasp']
gui=read(ROOT/'results/division/operator-interface-gui.json')
assert gui['operator_interface_sha256']==sha(ROOT/'src/interactive_division.py'),'stale operator interface'
assert gui['division_source_sha256']==sha(ROOT/'src/synthetic_division.py'),'stale GUI physics'
events=gui['operator_key_events']
assert any(e['key']==112 and e['state_after']=='PAUSED' for e in events),'pause missing'
assert any(e['key']==114 and e['state_before']=='PAUSED' and e['state_after']=='RUNNING' for e in events),'resume missing'
assert any(e['key']==107 and e['division_authorized'] for e in events),'division authorization missing'
assert any(e['key']==115 and e['state_after']=='STOPPED' for e in events),'operator stop missing'
assert gui['stop_reason']=='operator_stop' and gui['max_stopped_command_delta']==gui['working_max_stopped_command_delta']==0
assert gui['removed_spring_edges']==0 and gui['base_connected_to_distal'],'cut after operator stop'
demo=read(ROOT/'results/division/demo.json')
assert demo['success'] and demo['division_source_sha256']==sha(ROOT/'src/synthetic_division.py')
for name in ('demo.gif','demo.png','demo-division.png','measurements.png'):
 assert (ROOT/'results/division'/name).is_file(),name
result.update(integrity_verified=True,verified_case_reports=count,minus18_grasp_regression_passed=True,
              operator_pause_resume_authorize_stop_verified=True,nominal_recorded_division_verified=True,
              all_tasks_passed=all(s['successful_positive_tasks']==s['attempted_positive_tasks'] for s in result['sections'].values()))
out=ROOT/'results/research-status.json';out.write_text(json.dumps(result,indent=2,allow_nan=False),encoding='utf-8')
print(json.dumps(result,indent=2))
