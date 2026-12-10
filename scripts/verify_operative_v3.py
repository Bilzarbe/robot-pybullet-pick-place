"""Audit the frozen integrated matrix and GUI; keep integrity separate from success."""
import hashlib,json,math
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];out=ROOT/'results/operative-v3'
read=lambda path:json.loads(path.read_text(encoding='utf-8'))
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
status={'verified_at_utc':datetime.now(timezone.utc).isoformat(),'integrity_verified':False,
        'groups':{},'note':'Regressions, independent scenes and controls are distinct; no clinical success rate.'}
records={};sources=None
for group,count in (('regression',10),('new',10),('controls',10)):
 summary=read(out/f'summary-{group}.json');manifest=read(out/f'manifest-{group}.json')
 assert summary['completed'] and len(summary['cases'])==summary['expected_cases']==count,(group,'incomplete')
 assert summary['sources']==manifest['sources'],(group,'manifest sources')
 for name,digest in summary['sources'].items():assert sha(ROOT/'src'/name)==digest,(group,name,'stale source')
 if sources is None:sources=summary['sources']
 assert summary['sources']==sources,(group,'different physical sources')
 expected={c['name']:c for c in manifest['cases']}
 for name,entry in summary['cases'].items():
  r=read(out/entry['report']);spec=expected[name]
  assert r['sources']==sources and r['success']==entry['success'] and r['validation_passed']==entry['passed'],name
  assert r['scenario']==spec['scenario'] and r['config']==spec['config'],(name,'different conditions')
  assert r['contact_solver_iterations']==80 and r['contact_breaking_threshold_m']==.0005,name
  assert r['penalty_contact_stiffness_n_per_m']==5000 and r['penalty_contact_damping_ns_per_m']==2,name
  assert r['physics_parameters']['fixedTimeStep']==.001 and r['physics_parameters']['numSolverIterations']==80,name
  assert r['total_tool_attachment_constraints']==0,(name,'attachment')
  if r['state']=='STOPPED':
   assert r['max_stopped_command_delta']==r['working_max_stopped_command_delta']==r['max_stopped_grip_torque_delta']==0,name
   assert r.get('max_stopped_edge_count_delta',0)==0,(name,'topology changed after stop')
  if spec['scene']=='division':
   keys=[tuple(k) for e in r['division_events'] for k in e['removed_edge_keys']]
   authorized={tuple(k) for k in r['authorized_edge_keys']}
   assert len(authorized)==40 and len(keys)==len(set(keys))==r['removed_spring_edges'],name
   assert set(keys)<=authorized and all((a<24)!=(b<24) for a,b in keys),name
   for event in r['division_events']:
    actual=math.dist(event['blade_tip_m'],event['local_bridge_target_m'])*1000
    assert abs(actual-event['tip_to_local_target_mm'])<1e-6 and actual<=1.5,name
    assert event['farthest_removed_link_midpoint_mm']<=3.5 and event['authorized'],name
   if spec['expectation'] in ('no-cut','wait'):
    assert r['removed_spring_edges']==0 and not r['divided'] and r['base_connected_to_distal'],name
   if spec['expectation']=='one-pass':
    assert len(r['division_events'])==1 and 0<r['removed_spring_edges']<=40 and r['state']=='STOPPED',name
   if r['success']:
    assert r['peak_core_contact_penetration_mm']<=r['core_contact_penetration_limit_mm']==.4,name
    assert r['divided'] and not r['base_connected_to_distal'] and set(keys)==authorized,name
    assert r['final_seam_gap_mm']-r['initial_seam_gap_mm']>2 and r['final_bilateral_grasp'],name
    assert r['minimum_cut_site_exposure']>=.8 and r['minimum_cut_context']>=.4,name
    assert r['peak_blade_normal_sum_n']<=r['blade_normal_limit_n'] and r['peak_blade_resultant_n']<=r['blade_resultant_limit_n'],name
  records[name]=r
 assert summary['all_passed']==all(e['passed'] for e in summary['cases'].values()),group
 status['groups'][group]={'complete':True,'expected_cases':count,'passed_expectations':sum(e['passed'] for e in summary['cases'].values()),
  'successful_positive_tasks':sum(e['success'] for e in summary['cases'].values() if e['expectation']=='task'),
  'failed_cases':[{'case':n,'reason':e['stop_reason']} for n,e in summary['cases'].items() if not e['passed']]}

gui=read(out/'operator-gui.json')
assert gui['robust_interface_sha256']==sha(ROOT/'src/robust_ui.py')
assert gui['operator_interface_sha256']==sha(ROOT/'src/interactive_division.py')
assert gui['operative_interface_sha256']==sha(ROOT/'src/operative_ui.py')
assert gui['contact_stable_source_sha256']==sources['contact_stable_division.py']
assert gui['robust_source_sha256']==sources['robust_division.py']
assert gui['observation_source_sha256']==sources['observed_division.py']
for key,state in ((97,'RUNNING'),(112,'PAUSED'),(114,'RUNNING'),(107,'RUNNING'),(115,'STOPPED')):
 assert any(e['key']==key and e['state_after']==state for e in gui['operator_key_events']),(key,'GUI event missing')
assert gui['stop_reason']=='operator_stop' and gui['removed_spring_edges']==0 and gui['base_connected_to_distal']
assert gui['max_stopped_command_delta']==gui['working_max_stopped_command_delta']==gui['max_stopped_grip_torque_delta']==gui['max_stopped_edge_count_delta']==0
demo=read(out/'demo.json')
assert demo['success'] and demo['sources']==sources and demo['recorded_regression_case']=='plus12'
assert demo['peak_core_contact_penetration_mm']<=.4
for name in ('demo.gif','demo.png','measurements.png'):assert (out/name).is_file(),name
assert demo['scenario']==records['plus12']['scenario'] and demo['config']==records['plus12']['config']
assert demo['removed_spring_edges']==40 and not demo['base_connected_to_distal'] and demo['final_bilateral_grasp']
aux=read(ROOT/'results/robust-development/no-grip/summary.json')
assert aux['completed'] and aux['all_passed'] and len(aux['cases'])==6
for n,h in aux['sources'].items():assert sha(ROOT/'src'/n)==h,('auxiliary negative',n)
for name in aux['cases']:
 r=read(ROOT/'results/robust-development/no-grip'/f'{name}.json')
 assert r['validation_passed'] and not r['success'] and r['removed_spring_edges']==0 and r['base_connected_to_distal'],name
 assert r['max_stopped_command_delta']==r['working_max_stopped_command_delta']==r['max_stopped_grip_torque_delta']==r['max_stopped_edge_count_delta']==0,name
history=read(out/'historical-precision-audit.json')
assert history['verification_only'] and history['no_physics_rerun'] and history['audit']['completed'] and history['audit']['all_passed']
assert len(history['audit']['cases'])==3
for filename,h in history['original_report_sha256'].items():assert sha(ROOT/'results/precision-v2'/filename)==h,filename
for c in history['audit']['cases'].values():assert c['source_sha256']==sources['dvrk_pick_place.py']
notes=read(out/'execution-notes.json')
assert notes['unique_case_reports']==len(records)==30 and notes['repeat']['case']=='unseen-09'
first=read(out/'summary-unseen-09.json')['cases']['unseen-09'];second=records['unseen-09']
assert first['success'] and second['success'] and all(first[k]==second[k] for k in notes['repeat']['compared_fields'])

status.update(integrity_verified=True,sources=sources,verified_case_reports=len(records),
 gui_authorize_pause_resume_cut_authorize_stop_verified=True,recorded_plus12_complete=True,
 auxiliary_no_grip_controls_verified=6,historical_precision_batches_verified=3,
 known_division_cases_completed=sum(records[n]['success'] for n in ('nominal','mirrored','minus18','plus12')),
 known_division_case_count=4,
 previous_new_case_tasks_completed=sum(records[f'fresh-{i:02d}']['success'] for i in range(1,7)),
 previous_new_case_count=6,
 all_expectations_passed=all(r['validation_passed'] for r in records.values()))
for name,r in records.items():
 if r['success']:
  for field,limit in (('peak_resultant_contact_force_n','force_limit_n'),('peak_normal_contact_sum_n','normal_force_limit_n'),('peak_axial_tensile_strain','strain_limit')):
   assert r[field]<=r['config'][limit],(name,field,'limit exceeded')
(out/'status.json').write_text(json.dumps(status,indent=2,allow_nan=False),encoding='utf-8')
print(json.dumps(status,indent=2))
