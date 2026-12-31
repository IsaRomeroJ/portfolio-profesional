"""Estudio de calidad complementario, completamente sintético.
Python 3.10+; NumPy. Genera datos, métricas y dashboard autónomo.
"""
import csv
import json
import math
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
RNG = np.random.default_rng(20261230)
LSL, USL, TARGET = 80.0, 90.0, 85.0
A2, D3, D4, D2 = 0.577, 0.0, 2.114, 2.326
PHASES = ("Base", "Piloto", "Seguimiento")

def write_csv(name, rows):
    with (ROOT / name).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

measurements = []
groups = {}
for phase, mu, sigma in zip(PHASES, (83.5, 85.0, 85.15), (1.65, 0.95, 1.02)):
    # 25 rational subgroups, five consecutive readings per subgroup.
    values = np.round(RNG.normal(mu, sigma, (25, 5)), 3)
    groups[phase] = values
    for i, row in enumerate(values, 1):
        for j, x in enumerate(row, 1):
            measurements.append(dict(fase=phase, subgrupo=i, lectura=j,
                         pasante_pct=float(x), fuera_especificacion=int(x < LSL or x > USL)))
write_csv("observaciones_ctq.csv", measurements)

def limits(values):
    means, ranges = values.mean(axis=1), np.ptp(values, axis=1)
    center, rbar = float(means.mean()), float(ranges.mean())
    return dict(center=center, x_lcl=center-A2*rbar, x_ucl=center+A2*rbar,
                r_center=rbar, r_lcl=D3*rbar, r_ucl=D4*rbar)

def evaluate(phase):
    values = groups[phase]
    x = values.ravel()
    means, ranges = values.mean(axis=1), np.ptp(values, axis=1)
    within = float(ranges.mean()/D2)
    overall = float(x.std(ddof=1))
    m = float(x.mean())
    reference = "Piloto" if phase == "Seguimiento" else phase
    lim = limits(groups[reference])
    xb = (means < lim["x_lcl"]) | (means > lim["x_ucl"])
    rb = (ranges < lim["r_lcl"]) | (ranges > lim["r_ucl"])
    cp = (USL-LSL)/(6*within)
    cpk = min(USL-m,m-LSL)/(3*within)
    pp = (USL-LSL)/(6*overall)
    ppk = min(USL-m,m-LSL)/(3*overall)
    defects = int(((x < LSL) | (x > USL)).sum())
    edges = np.arange(77, 93.01, 0.5)
    counts, _ = np.histogram(x, bins=edges)
    assert counts.sum() == len(x), "Histogram coverage"
    return dict(phase=phase, n=len(x), subgroups=len(values), mean=m, within=within,
                overall=overall, cp=cp, cpk=cpk, pp=pp, ppk=ppk, defects=defects,
                yield_pct=100*(1-defects/len(x)), dpmo=defects/len(x)*1e6,
                means=means.tolist(), ranges=ranges.tolist(), limits=lim,
                x_flags=np.flatnonzero(xb).astype(int).tolist(), r_flags=np.flatnonzero(rb).astype(int).tolist(),
                flags_total=int((xb|rb).sum()), ref=reference,
                bins=[dict(lo=float(edges[i]), hi=float(edges[i+1]), count=int(counts[i])) for i in range(len(counts))],
                values=x.tolist())

stats = [evaluate(p) for p in PHASES]
# Crossed random-effects Gage R&R, balanced 10 parts × 3 operators × 3 repeats.
p, o, r = 10, 3, 3
parts = np.linspace(80.7, 89.2, p) + RNG.normal(0, .10, p)
operators = RNG.normal(0, .065, o)
interaction = RNG.normal(0, .035, (p,o))
y = np.round(parts[:,None,None]+operators[None,:,None]+interaction[:,:,None]+RNG.normal(0,.115,(p,o,r)),3)
msa_rows = [dict(pieza=i+1, operador=chr(65+j), repeticion=k+1, pasante_pct=float(y[i,j,k]))
            for i in range(p) for j in range(o) for k in range(r)]
write_csv("mediciones_msa.csv", msa_rows)
grand=float(y.mean()); pm=y.mean(axis=(1,2)); om=y.mean(axis=(0,2)); pom=y.mean(axis=2)
ss_p=o*r*np.sum((pm-grand)**2)
ss_o=p*r*np.sum((om-grand)**2)
ss_po=r*np.sum((pom-pm[:,None]-om[None,:]+grand)**2)
ss_e=np.sum((y-pom[:,:,None])**2)
dfs=[p-1,o-1,(p-1)*(o-1),p*o*(r-1)]
ss=[float(z) for z in (ss_p,ss_o,ss_po,ss_e)]
ms=[a/b for a,b in zip(ss,dfs)]
ve=ms[3]; vpo=max(0,(ms[2]-ms[3])/r); vo=max(0,(ms[1]-ms[2])/(p*r)); vp=max(0,(ms[0]-ms[2])/(o*r))
vg=ve+vpo+vo; vt=vg+vp
grr=100*math.sqrt(vg/vt)
msa=dict(n=p*o*r, parts=p, operators=o, repeats=r, grr_pct=grr,
         tolerance_pct=100*6*math.sqrt(vg)/(USL-LSL),
         ndc=int(1.41*math.sqrt(vp/vg)),
         components=[dict(name=n,variance=float(v),pct=100*float(v)/vt) for n,v in
                    zip(("Repetibilidad","Operador","Interacción","Pieza"),(ve,vo,vpo,vp))],
         anova=[dict(source=n,df=d,ss=s,ms=m) for n,d,s,m in zip(("Pieza","Operador","Pieza × operador","Repetibilidad"),dfs,ss,ms)])
assert abs(sum(z["pct"] for z in msa["components"])-100)<1e-8
assert len(measurements)==375 and len(msa_rows)==90
assert all(s["n"]==125 and s["defects"]==sum(v<LSL or v>USL for v in s["values"]) for s in stats)
assert abs(sum(ss)-float(np.sum((y-grand)**2)))<1e-6
assert all(s["cpk"]<=s["cp"]+1e-9 and s["ppk"]<=s["pp"]+1e-9 for s in stats)
summary=dict(version="1.0", seed=20261230, lsl=LSL,usl=USL,target=TARGET,phases=stats,msa=msa,
             checks={"observaciones":375,"msa":90,"reconciliacion_anova":True,"limites_especificacion":True,
                     "histograma_reconciliado":True,"capacidad_coherente":True})
(ROOT/"quality_summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
# Include auditable metrics for import to BI.
write_csv("indicadores_fase.csv", [{k:s[k] for k in ["phase","n","subgroups","mean","within","overall","cp","cpk","pp","ppk","defects","yield_pct","dpmo","flags_total"]} for s in stats])
template=ROOT/"dashboard_template.html"
if template.exists():
    (ROOT/"index.html").write_text(template.read_text(encoding="utf8").replace("__QUALITY__",json.dumps(summary,ensure_ascii=False,separators=(",",":"))),encoding="utf8")
for s in stats:
    print(s["phase"], "Cpk=",round(s["cpk"],3),"defectos=",s["defects"],"señales=",s["flags_total"])
print("MSA %GRR",round(grr,2),"ndc",msa["ndc"])
