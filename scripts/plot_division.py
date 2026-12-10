"""Plot measured grip and actual spring topology changes from the recorded run."""
import json,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.cache/matplotlib'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
r=json.loads((ROOT/'results/division/demo.json').read_text(encoding='utf-8'))
s,g=r['samples'],r['grip_samples']
t=[v['time_s'] for v in s];tg=[v['step']/1000 for v in g]
fig,axes=plt.subplots(5,1,figsize=(11,12),layout='constrained')
axes[0].plot(t,[v['normal_contact_sum_n'] for v in s],color='#14716f')
axes[0].axhline(r['config']['normal_force_limit_n'],ls='--',color='#b06a5d',label='Alarma del ensayo')
axes[0].set_ylabel('Compresión medida\nen agarre (N)');axes[0].legend(frameon=False,fontsize=8)
axes[1].plot(tg,[v['relative_grip_slip_mm'] for v in g],color='#527ca0')
axes[1].set_ylabel('Cambio relativo\nnúcleo-punta (mm)')
axes[2].plot(t,[100*v['max_axial_tensile_strain'] for v in s],color='#a2633d')
axes[2].set_ylabel('Extensión axial\nmáxima (%)')
times=[0.];counts=[r['initial_spring_edges']];count=counts[0]
for event in r['division_events']:
 count-=event['removed_edge_count'];times.append(event['step']/1000);counts.append(count)
times.append(r['simulated_seconds']);counts.append(count)
axes[3].step(times,counts,where='post',color='#91576b')
axes[3].set_ylabel('Muelles activos');axes[3].set_xlabel('Tiempo simulado (s)')
for ax in axes[:4]:
 ax.grid(alpha=.18);ax.set_xlim(0,r['simulated_seconds'])
 for event in r['division_events']:ax.axvline(event['step']/1000,color='#777777',ls=':',alpha=.45)
axes[4].bar(['Antes de aproximar el corte','Después de retirar y elevar'],
 [r['initial_seam_gap_mm'],r['final_seam_gap_mm']],color=['#88a4a5','#397979'],width=.45)
axes[4].set_ylabel('Distancia entre centros\nde anillos de sección (mm)')
for ax in axes:ax.spines[['right','top']].set_visible(False)
fig.suptitle('División mecánica del tubo sintético\nFuerzas del simulador, agarre y conectividad física',fontsize=15)
fig.supxlabel('Sin validación clínica. Curvas a 20 Hz, máximos a 1 kHz. El corte elimina enlaces; no modela fuerzas de tijeras.',fontsize=9)
out=ROOT/'results/division/measurements.png';fig.savefig(out,dpi=150);plt.close(fig);print(out)
