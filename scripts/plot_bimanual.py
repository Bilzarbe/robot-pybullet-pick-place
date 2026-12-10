"""Plot actual two-arm telemetry with occlusion metrics kept separate."""
import json
import os
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.cache/matplotlib'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

r = json.loads((ROOT/'results/bimanual/nominal.json').read_text(encoding='utf-8'))
s,w = r['samples'],r['work_samples']
t = [x['time_s'] for x in s]; tw = [x['step']/r['physics_hz'] for x in w]
fig,axes = plt.subplots(5,1,figsize=(11,11),sharex=True,layout='constrained')
axes[0].plot(t,[x['traction_n'] for x in s],color='#14716f')
axes[0].set_ylabel('Brazo 1: resultante\nde contacto (N)')
axes[1].plot(t,[100*x['max_axial_tensile_strain'] for x in s],color='#ab623a')
axes[1].set_ylabel('Extensión axial\ndel tubo (%)')
axes[2].plot(tw,[x['normal_contact_n']*1000 for x in w],color='#49729b')
axes[2].set_ylabel('Brazo 2: contacto\nnormal (mN)')
axes[3].plot(tw,[x['patch_displacement_mm'] for x in w],color='#934b69')
axes[3].set_ylabel('Desplazamiento\ndel parche (mm)')
for field,label,color in [('tissue_exposure_fraction','Exposición sin oclusión del brazo 2','#25805c'),
                          ('raw_visible_fraction','Objetivo visible con herramientas','#945eac'),
                          ('surrounding_context_visible_fraction','Contexto alrededor del contacto','#b47a2c')]:
 axes[4].plot(tw,[100*x[field] for x in w],label=label,color=color,lw=1.5)
axes[4].set_ylabel('Visibilidad (%)'); axes[4].set_ylim(-3,104)
axes[4].legend(loc='lower left',fontsize=8,frameon=False)
axes[-1].set_xlabel('Tiempo simulado (s)')
for ax in axes:
 ax.grid(alpha=.18); ax.spines[['right','top']].set_visible(False)
 if tw: ax.axvspan(tw[0],tw[-1],color='#7890a0',alpha=.07)
 for event in r['virtual_camera_reframes']: ax.axvline(event['step']/r['physics_hz'],color='#555555',ls=':',alpha=.5)
fig.suptitle('Dos PSM: mantener exposición, contactar y retirarse\nBanco sintético con parche elástico separado; sin validación clínica',fontsize=14)
fig.supxlabel('Curvas a 20 Hz; máximos y contactos en JSON a 1 kHz. Línea punteada: cambio de vista virtual.',fontsize=9)
out=ROOT/'results/bimanual/measurements.png'; fig.savefig(out,dpi=150); plt.close(fig)
print(out)
