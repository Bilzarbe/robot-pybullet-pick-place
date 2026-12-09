"""Plot recorded measurements; run in the optional analysis environment."""
import argparse
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("MPLCONFIGDIR",str(ROOT/".cache/matplotlib"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

parser = argparse.ArgumentParser()
parser.add_argument("--input",type=Path,default=ROOT/"results/appendix-adaptive/nominal.json")
parser.add_argument("--output",type=Path,default=ROOT/"results/appendix-adaptive/measurements.png")
args = parser.parse_args()
report = json.loads(args.input.read_text(encoding="utf-8"))
samples = report["samples"]
t = [s["time_s"] for s in samples]
fig,axes = plt.subplots(4,1,figsize=(10,9),sharex=True,layout="constrained")
fields = [("traction_n",1,"Resultante de contacto (N)","#126b70"),
          ("normal_contact_sum_n",1,"Suma normal de contacto (N)","#526da1"),
          ("max_axial_tensile_strain",100,"Extensión axial máxima (%)","#a65a32"),
          ("visible_fraction",100,"Región objetivo visible (%)","#358354")]
for ax,(field,scale,label,color) in zip(axes,fields):
    ax.plot(t,[s[field]*scale for s in samples],color=color,lw=2)
    ax.set_ylabel(label)
    ax.grid(alpha=0.18)
    ax.spines[["right","top"]].set_visible(False)
    for action in report.get("actions",[]): ax.axvline(action["step"]/report["physics_hz"],color="#777777",alpha=0.15,lw=0.8)
axes[-1].axhline(report["config"]["visibility_goal"]*100,ls="--",lw=1,color="#555555",label="Objetivo del ensayo")
axes[-1].set_ylim(-3,103)
axes[-1].set_xlabel("Tiempo simulado (s)")
axes[-1].legend(loc="lower right",frameon=False)
fig.suptitle("Exposición adaptable de un fantoma sintético\nFuerzas del simulador, deformación y visibilidad geométrica",fontsize=15)
fig.supxlabel("Curvas muestreadas a 20 Hz. Los máximos de los JSON se calculan a 1 kHz. Sin validación clínica.",fontsize=9)
args.output.parent.mkdir(parents=True,exist_ok=True)
fig.savefig(args.output,dpi=150)
plt.close(fig)
print(args.output)
