"""Measured native contacts, moving-target errors and irreversible topology."""
import json,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.cache/matplotlib'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
out=ROOT/'results/operative-v3';r=json.loads((out/'demo.json').read_text(encoding='utf-8'))
site=r['cut_site_samples'];track=r['tracking_samples'];grip=r['grip_samples']
fig,axes=plt.subplots(5,1,figsize=(11,12),sharex=True,layout='constrained')
time=lambda samples:[s['step']/1000 for s in samples]
axes[0].plot(time(grip),[s['normal_sum_n'] for s in grip],color='#14716f')
axes[0].set_ylabel('Compresión medida\ndel agarre (N)')
axes[1].plot(time(site),[s['blade_normal_sum_n'] for s in site],color='#8a6173',label='Suma normal de contacto')
axes[1].plot(time(site),[s['blade_resultant_n'] for s in site],color='#527ca0',label='Resultante de contacto')
axes[1].set_ylabel('Herramienta–fantoma\ncontacto nativo (N)');axes[1].legend(fontsize=8,frameon=False)
axes[2].plot(time(track),[s['tip_error_mm'] for s in track],color='#a2633d')
axes[2].axhline(1.5,color='#777777',ls='--',label='Permiso de corte, no límite de aproximación')
axes[2].set_ylabel('Error al objetivo\nlocal activo (mm)');axes[2].legend(fontsize=8,frameon=False)
axes[3].plot(time(site),[100*s['site_exposure_fraction'] for s in site],label='Labios, sin oclusión intencional de herramienta',color='#25805c')
axes[3].plot(time(site),[100*s['site_raw_visible_fraction'] for s in site],label='Visibilidad directa con herramientas',color='#945eac')
axes[3].plot(time(site),[100*s['context_visible_fraction'] for s in site],label='Contexto de superficie vecina',color='#b47a2c')
axes[3].set_ylabel('Observación de\nla sección (%)');axes[3].set_ylim(-3,103);axes[3].legend(fontsize=7,frameon=False,loc='lower left')
times=[0.];counts=[444];count=444
for event in r['division_events']:
 count-=event['removed_edge_count'];times.append(event['step']/1000);counts.append(count)
times.append(r['simulated_seconds']);counts.append(count)
axes[4].step(times,counts,where='post',color='#91576b');axes[4].set_ylabel('Muelles activos')
for ax in axes:
 ax.grid(alpha=.18);ax.spines[['right','top']].set_visible(False)
 for event in r['division_events']:ax.axvline(event['step']/1000,color='#777777',ls=':',alpha=.5)
axes[-1].set_xlabel('Tiempo simulado (s)')
fig.suptitle('Regresión +12°: contacto elástico y división guiada\nModelo masa-muelles, con estado exacto del simulador',fontsize=15)
fig.supxlabel('Contactos del motor, no fuerzas de tijeras calibradas. Observación por geometría, sin percepción por imagen ni validación clínica.',fontsize=9)
fig.savefig(out/'measurements.png',dpi=150);plt.close(fig);print(out/'measurements.png')
