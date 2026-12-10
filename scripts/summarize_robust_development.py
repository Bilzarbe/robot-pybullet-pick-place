"""Inventory complete exploratory reports; never pool them as validation."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];folder=ROOT/'results/robust-development'
known=sorted((p.stem for p in (ROOT/'results/operative-v2').glob('*.json') if p.stem.startswith('fresh-') or p.stem in ('nominal','mirrored','plus12','minus18')),key=len,reverse=True)
groups={};count=0
new_sources=('robust_source_sha256','stable_grasp_source_sha256','observation_source_sha256',
             'settled_grasp_source_sha256','load_aware_source_sha256','contact_stable_source_sha256')
for path in sorted(folder.glob('*.json')):
 case=next((n for n in known if path.stem.endswith('-'+n)),None)
 if case is None:continue
 r=json.loads(path.read_text(encoding='utf-8'));tag=path.stem[:-len(case)-1]
 for key in new_sources:
  if key not in r:continue
  snapshot=folder/'source-snapshots'/(r[key]+'.py')
  assert snapshot.exists(),(path.name,key,'missing source')
  assert hashlib.sha256(snapshot.read_bytes()).hexdigest()==r[key],(path.name,'source mismatch')
 group=groups.setdefault(tag,{'complete_reports':0,'completed_tasks':0,'cases':{}})
 group['complete_reports']+=1;group['completed_tasks']+=int(r['success']);count+=1
 group['cases'][case]={'success':r['success'],'stop_reason':r['stop_reason'],'report':path.name,
  'removed_edges':r.get('removed_spring_edges',0),'sources':{k:r[k] for k in new_sources if k in r}}
summary={'note':'Exploratory observations of known cases across different source versions and parameters; not independent validation. Interrupted trials without a final report are excluded.',
 'metadata_correction':'dev4 grip_effort_slew_nm_per_s is stale metadata; that version used inherited effort regulation. Consult its archived source and measured grip_samples, not that field.',
 'verified_complete_reports':count,'source_snapshots_verified':True,'groups':groups}
(folder/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False),encoding='utf-8')
print(json.dumps({tag:{k:v for k,v in g.items() if k!='cases'} for tag,g in groups.items()},indent=2))
