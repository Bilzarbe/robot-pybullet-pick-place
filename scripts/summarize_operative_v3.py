"""Summarize complete frozen case reports, including independently run cases.

Run only after group writers have ended. This does not execute physics.
"""
import json,hashlib,argparse
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];out=ROOT/'results/operative-v3'
read=lambda path:json.loads(path.read_text(encoding='utf-8'))
parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--group',choices=('regression','new','controls','all'),default='all');args=parser.parse_args()
for group in ('regression','new','controls') if args.group=='all' else (args.group,):
 manifest=read(out/f'manifest-{group}.json');sources=manifest['sources']
 for n,h in sources.items():assert hashlib.sha256((ROOT/'src'/n).read_bytes()).hexdigest()==h,n
 summary={'measured_at_utc':datetime.now(timezone.utc).isoformat(),'expected_cases':len(manifest['cases']),
          'completed':False,'all_passed':False,'sources':sources,'cases':{},'aggregation':'Complete physical case reports; no simulation rerun'}
 for spec in manifest['cases']:
  name=spec['name'];path=out/(name+'.json')
  assert path.exists(),(group,name,'missing report')
  r=read(path)
  assert r['sources']==sources and r['validation_case']==name and r['validation_group']==group,name
  assert r['scenario']==spec['scenario'] and r['config']==spec['config'],name
  fields=('success','state','stop_reason','peak_grip_slip_mm','wall_seconds','divided','removed_spring_edges',
   'base_connected_to_distal','minimum_cut_site_exposure','minimum_cut_context','peak_blade_normal_sum_n',
   'initial_seam_gap_mm','final_seam_gap_mm')
  entry={key:r[key] for key in fields}
  entry.update(passed=r['validation_passed'],group=group,scene=spec['scene'],expectation=spec['expectation'],report=path.name)
  summary['cases'][name]=entry
 summary['completed']=True;summary['all_passed']=all(c['passed'] for c in summary['cases'].values())
 (out/f'summary-{group}.json').write_text(json.dumps(summary,indent=2,allow_nan=False),encoding='utf-8')
 print(group,sum(c['passed'] for c in summary['cases'].values()),'/',summary['expected_cases'])
