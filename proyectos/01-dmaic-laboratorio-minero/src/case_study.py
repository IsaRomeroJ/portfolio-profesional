"""Proyecto demostrativo DMAIC: laboratorio ficticio. Datos SIMULADOS, no resultados de una empresa."""
from pathlib import Path
import csv, json, sqlite3, math, hashlib
from datetime import date, timedelta
from collections import Counter
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data"; RESULTS=ROOT/"results"
DATA.mkdir(exist_ok=True); RESULTS.mkdir(exist_ok=True)
SEED=82026
rng=np.random.default_rng(SEED)
start=date(2026,7,1)
SLA=480; COST=14500; IDEAL=17; DAYS=98
def phase(i): return "Baseline" if i<56 else ("Piloto" if i<84 else "Control")
def gen():
 batches=[]; shifts=[]; seq=0
 for i in range(DAYS):
  day=start+timedelta(days=i); ph=phase(i); day_shock=rng.normal(0,18)
  for line in ["A","B"]:
   treated=line=="A" and ph!="Baseline"; line_effect=15 if line=="A" else 0
   for turn in ["Día","Noche"]:
    night=turn=="Noche"
    downtime=int(np.clip(round(rng.normal(74-27*treated+10*night,14)),20,138))
    planned=480; run=planned-downtime
    n=int(np.clip(round(rng.normal(18+2*treated-0.5*night,1.7)),13,min(23,run//IDEAL)))
    shift_id=f"{day.isoformat()}-{line}-{turn}"
    bad=0
    for j in range(n):
     seq+=1; typ=rng.choice(["Roca","Concentrado","Suelo"],p=[.46,.30,.24]); priority=rng.choice(["Normal","Urgente"],p=[.83,.17])
     complexity={"Roca":24,"Concentrado":12,"Suelo":0}[typ]
     p_bad=.105+.025*(line=="A")+.021*night+.016*(typ=="Roca")-.083*treated
     rework=int(rng.random()<p_bad)
     cause=rng.choice(["Etiquetado","Granulometría","Registro incompleto","Contaminación","Otros"],p=([.33,.28,.22,.10,.07] if not treated else [.16,.33,.22,.16,.13])) if rework else "Sin defecto"
     queue=max(35,round(rng.normal(238+line_effect+day_shock+22*night-62*treated-50*(priority=="Urgente"),48),1))
     prep=max(32,round(rng.normal(120+complexity-14*treated,19),1))
     review=max(16,round(rng.normal(82+8*night-13*treated,24),1))
     redo=round(rng.uniform(45,100),1) if rework else 0.0
     lead=round(queue+prep+review+redo,1)
     batches.append([f"L{seq:06d}",day.isoformat(),i//7+1,ph,line,turn,shift_id,typ,priority,queue,prep,review,redo,rework,cause,lead,int(lead<=SLA),rework*COST])
     bad+=rework
    shifts.append([shift_id,day.isoformat(),i//7+1,ph,line,turn,planned,downtime,run,n,n-bad,IDEAL])
 cols="batch_id fecha semana fase linea turno shift_id tipo prioridad cola_min preparacion_min validacion_min retrabajo_min retrabajo causa_res principal_min sla_ok costo_retrabajo_clp".split()
 df=pd.DataFrame(batches,columns=cols)
 # Raw includes explicitly manufactured bad records and duplicate keys for ETL exercises.
 raw=pd.concat([df,df.iloc[[33,75,111,260,509,1400,1800]].copy()],ignore_index=True)
 badrows=df.iloc[:4].copy(); badrows["batch_id"]=["INVALID-1","INVALID-2","INVALID-3","INVALID-4"]
 badrows.loc[badrows.index[0],"cola_min"]=-2
 badrows.loc[badrows.index[1],"linea"]="X"
 badrows.loc[badrows.index[2],"principal_min"]=99999
 badrows.loc[badrows.index[3],"retrabajo"]=2
 raw=pd.concat([raw,badrows],ignore_index=True)
 raw.to_csv(DATA/"lotes_raw.csv",index=False,encoding="utf-8")
 sh=pd.DataFrame(shifts,columns="shift_id fecha semana fase linea turno plan_min parada_min run_min lotes first_pass ideal_min".split())
 sh.to_csv(DATA/"turnos.csv",index=False,encoding="utf-8")
 return raw,sh
def clean(raw,sh):
    rows=[]; seen=set(); rejected=[]
    shift_keys=set(sh.shift_id)
    for i,r in raw.iterrows():
     reasons=[]
     if r.batch_id in seen: reasons.append("ID duplicado")
     else: seen.add(r.batch_id)
     if r.linea not in ("A","B") or r.turno not in ("Día","Noche") or r.fase not in ("Baseline","Piloto","Control"):reasons.append("categoría inválida")
     if r.shift_id not in shift_keys: reasons.append("turno inexistente")
     if min(r.cola_min,r.preparacion_min,r.validacion_min,r.retrabajo_min)<0:reasons.append("duración negativa")
     if not math.isclose(r.principal_min,r.cola_min+r.preparacion_min+r.validacion_min+r.retrabajo_min,abs_tol=.11):reasons.append("duración no reconcilia")
     if r.retrabajo not in (0,1) or r.sla_ok not in (0,1): reasons.append("indicador binario inválido")
     if r.sla_ok!=int(r.principal_min<=SLA):reasons.append("SLA inconsistente")
     if r.costo_retrabajo_clp!=r.retrabajo*COST:reasons.append("costo inconsistente")
     if (r.retrabajo==0)!=(r.causa_res=="Sin defecto"):reasons.append("causa incoherente")
     if reasons:rejected.append({"fila_raw":i+2,"batch_id":r.batch_id,"motivo":"; ".join(reasons)})
     else:rows.append(i)
    d=raw.iloc[rows].copy()
    assert d.batch_id.is_unique
    assert (d.groupby("shift_id").size().reindex(sh.shift_id).values==sh.lotes.values).all()
    assert (d.groupby("shift_id").retrabajo.sum().reindex(sh.shift_id).values==(sh.lotes-sh.first_pass).values).all()
    d.to_csv(DATA/"lotes_limpios.csv",index=False,encoding="utf-8")
    pd.DataFrame(rejected).to_csv(RESULTS/"rechazos_etl.csv",index=False,encoding="utf-8")
    return d,rejected
def metrics(d,s):
    n=len(d); plan=float(s.plan_min.sum()); run=float(s.run_min.sum()); total=int(s.lotes.sum()); good=int(s.first_pass.sum())
    assert n==total
    av=run/plan; perf=float((s.ideal_min*s.lotes).sum())/run; quality=good/total
    return dict(n=n,mean_min=float(d.principal_min.mean()),median_min=float(d.principal_min.median()),p90_min=float(d.principal_min.quantile(.9)),sla=float(d.sla_ok.mean()),rework=float(d.retrabajo.mean()),defects=int(d.retrabajo.sum()),dpmo=float(d.retrabajo.mean()*1e6),availability=av,performance=perf,quality=quality,oee=av*perf*quality,cost=int(d.costo_retrabajo_clp.sum()),days=int(d.fecha.nunique()))
def ols_cluster(d):
    # Difference-in-differences with line/phase interaction, shift, product type and priority controls.
    # Day-clustered sandwich covariance: accounts for same-day shared shocks, approximate normal CI.
    q=d[d.fase.isin(["Baseline","Piloto"])].copy()
    a=(q.linea=="A").astype(float).values; p=(q.fase=="Piloto").astype(float).values
    X=np.column_stack([np.ones(len(q)),a,p,a*p,(q.turno=="Noche").astype(float),(q.tipo=="Roca").astype(float),(q.tipo=="Concentrado").astype(float),(q.prioridad=="Urgente").astype(float)])
    y=q.principal_min.to_numpy(float)
    beta=np.linalg.lstsq(X,y,rcond=None)[0]; e=y-X@beta
    bread=np.linalg.inv(X.T@X); meat=np.zeros((X.shape[1],X.shape[1]))
    for key in q.fecha.unique():
      ix=(q.fecha==key).to_numpy(); u=X[ix].T@e[ix]; meat+=np.outer(u,u)
    G=q.fecha.nunique(); N=len(q); K=X.shape[1]
    cov=bread@meat@bread*(G/(G-1))*((N-1)/(N-K))
    se=np.sqrt(np.maximum(np.diag(cov),0)); b=float(beta[3]); s=float(se[3])
    return {"interaction_min":b,"se_cluster_day":s,"ci95_low":b-1.96*s,"ci95_high":b+1.96*s,"clusters":int(G),"n":int(N),"r2":float(1-(e@e)/((y-y.mean())@(y-y.mean()))),"design":"OLS con interacción línea A × piloto, controles por turno, tipo y prioridad; errores agrupados por día."}
def daily_bootstrap(d):
    # Daily rates, equal-day weighting; parallel comparison of changes, no causal proof.
    dd=d[d.fase.isin(["Baseline","Piloto"])].groupby(["fecha","fase","linea"]).agg(rework=("retrabajo","mean"),sla=("sla_ok","mean"),lead=("principal_min","mean")).reset_index()
    out={}
    brng=np.random.default_rng(SEED+1)
    for k in ["rework","sla","lead"]:
      piv=dd.pivot(index=["fase","fecha"],columns="linea",values=k)
      b=(piv.loc["Baseline","A"]-piv.loc["Baseline","B"]).values
      p=(piv.loc["Piloto","A"]-piv.loc["Piloto","B"]).values
      draws=np.array([brng.choice(p,len(p),replace=True).mean()-brng.choice(b,len(b),replace=True).mean() for _ in range(3000)])
      out[k]={"did":float(p.mean()-b.mean()),"low":float(np.quantile(draws,.025)),"high":float(np.quantile(draws,.975)),"replications":3000,"estimand":"diferencia de promedios diarios (A-B), piloto menos baseline"}
    return out
def factorial():
    # Separate randomized simulated 2x2 lab experiment, not historical measurements.
    rr=np.random.default_rng(SEED+2); rows=[]; runid=0
    combos=[(a,b) for a in [0,1] for b in [0,1] for _ in range(30)]
    rr.shuffle(combos)
    for a,b in combos:
      runid+=1; y=max(15,round(rr.normal(119-13*a-18*b-5*a*b,10),2))
      rows.append([runid,a,b,y])
    ex=pd.DataFrame(rows,columns=["orden_aleatorio","checklist","prealistamiento","preparacion_min"])
    ex.to_csv(DATA/"experimento_2x2.csv",index=False)
    cell=ex.groupby(["checklist","prealistamiento"]).preparacion_min.agg(["count","mean","std"]).reset_index()
    X=np.column_stack([np.ones(len(ex)),ex.checklist,ex.prealistamiento,ex.checklist*ex.prealistamiento])
    y=ex.preparacion_min.values; b=np.linalg.lstsq(X,y,rcond=None)[0]; e=y-X@b
    se=np.sqrt(np.diag(np.linalg.inv(X.T@X)*(e@e/(len(y)-4))))
    return {"cells":cell.to_dict("records"),"coef":[{"term":k,"effect":float(v),"low":float(v-1.98*s),"high":float(v+1.98*s)} for k,v,s in zip(["Intercepto","Checklist (prealistamiento=0)","Prealistamiento (checklist=0)","Interacción"],b,se)],"n":len(ex)}
def main():
 raw,sh=gen();d,rej=clean(raw,sh)
 groups=[]
 for ph in ["Baseline","Piloto","Control"]:
  for line in ["A","B","Todas"]:
   q=d[d.fase.eq(ph) & (d.linea.eq(line) if line!="Todas" else True)]
   s=sh[sh.fase.eq(ph) & (sh.linea.eq(line) if line!="Todas" else True)]
   groups.append({"fase":ph,"linea":line,**metrics(q,s)})
 baseline=next(x for x in groups if x["fase"]=="Baseline" and x["linea"]=="A")
 pilot=next(x for x in groups if x["fase"]=="Piloto" and x["linea"]=="A")
 ctrl=next(x for x in groups if x["fase"]=="Control" and x["linea"]=="A")
 daily=d.groupby(["fecha","semana","fase","linea"]).agg(n=("batch_id","size"),defects=("retrabajo","sum"),mean_min=("principal_min","mean"),median_min=("principal_min","median"),sla=("sla_ok","mean"),cost=("costo_retrabajo_clp","sum")).reset_index()
 daily["p"]=daily.defects/daily.n
 daily["center"]=baseline["rework"]
 daily["ucl"]=np.minimum(1,daily.center+3*np.sqrt(daily.center*(1-daily.center)/daily.n))
 daily["lcl"]=np.maximum(0,daily.center-3*np.sqrt(daily.center*(1-daily.center)/daily.n))
 daily["signal"]=(daily.p>daily.ucl)|(daily.p<daily.lcl)
 # Comment: only line A chart is applicable to fixed line A baseline limits.
 daily.to_csv(RESULTS/"kpi_diario.csv",index=False)
 weekly=[]
 for (w,ph,line),q in d.groupby(["semana","fase","linea"]):
  s=sh[(sh.semana==w)&(sh.fase==ph)&(sh.linea==line)]
  weekly.append({"semana":int(w),"fase":ph,"linea":line,**metrics(q,s)})
 pd.DataFrame(weekly).to_csv(RESULTS/"kpi_semanal.csv",index=False)
 pareto=(d[(d.linea=="A")&(d.fase=="Baseline")&(d.retrabajo==1)].causa_res.value_counts()).rename_axis("causa").reset_index(name="n")
 pareto["share"]=pareto.n/pareto.n.sum();pareto["cum"]=pareto.share.cumsum();pareto.to_csv(RESULTS/"pareto_baseline_A.csv",index=False)
 boot=daily_bootstrap(d); regression=ols_cluster(d); doe=factorial()
 # Scenario only: adjusted change in first-pass defect rate, baseline throughput.
 annual_lots=baseline["n"]/baseline["days"]*250
 savings=max(0,-boot["rework"]["did"])*annual_lots*COST
 impl=3500000; recurring=600000
 annual_net=savings-recurring
 econ={"annual_lots":annual_lots,"cost_per_rework":COST,"adjusted_rework_reduction":max(0,-boot["rework"]["did"]),"gross_annual_scenario_clp":savings,"implementation_clp":impl,"annual_recurring_clp":recurring,"annual_operating_net_clp":annual_net,"year1_net_clp":annual_net-impl,"payback_months":12*impl/annual_net if annual_net>0 else None}
 data={"seed":SEED,"raw_rows":len(raw),"clean_rows":len(d),"rejected_rows":len(rej),"shift_rows":len(sh),"groups":groups,"weekly":weekly,"daily":daily[daily.linea=="A"].to_dict("records"),"pareto":pareto.to_dict("records"),"bootstrap":boot,"regression":regression,"doe":doe,"economics":econ,"baseline":baseline,"pilot":pilot,"control":ctrl,"baseline_signals":int(daily[(daily.linea=="A")&(daily.fase=="Baseline")].signal.sum()),"pilot_signals":int(daily[(daily.linea=="A")&(daily.fase=="Piloto")].signal.sum()),"follow_signals":int(daily[(daily.linea=="A")&(daily.fase=="Control")].signal.sum())}
 (RESULTS/"summary.json").write_text(json.dumps(data,ensure_ascii=False,indent=2,default=lambda o:o.item()),encoding="utf-8")
 # SQLite: normalized fact tables and reusable SQL views; test live aggregates against Python.
 db=RESULTS/"dmaic_demo.sqlite"; con=sqlite3.connect(db)
 d.to_sql("lotes",con,index=False,if_exists="replace"); sh.to_sql("turnos",con,index=False,if_exists="replace")
 con.executescript((ROOT/"sql"/"analisis.sql").read_text(encoding="utf-8-sig"))
 check=pd.read_sql_query("SELECT * FROM v_kpi_fase_linea ORDER BY fase,linea",con)
 for _,row in check.iterrows():
  g=next(x for x in groups if x["fase"]==row.fase and x["linea"]==row.linea)
  assert row.n==g["n"] and math.isclose(row.mean_min,g["mean_min"],rel_tol=1e-10)
  assert math.isclose(row.rework,g["rework"],rel_tol=1e-10) and math.isclose(row.oee,g["oee"],rel_tol=1e-10)
 check.to_csv(RESULTS/"sql_kpi_fase_linea.csv",index=False); con.close()
 checks={"id_unicos":d.batch_id.is_unique,"reconciliacion_raw":len(raw)==len(d)+len(rej),"reconciliacion_turnos":int(sh.lotes.sum())==len(d),"limites_oee":all(0<=g["oee"]<=1 for g in groups),"sql_python":True,"raw_sha256":hashlib.sha256((DATA/"lotes_raw.csv").read_bytes()).hexdigest()}
 assert all(v for k,v in checks.items() if k!="raw_sha256")
 (RESULTS/"verificacion.json").write_text(json.dumps(checks,indent=2),encoding="utf-8")
 print(json.dumps({k:data[k] for k in ["clean_rows","raw_rows","rejected_rows","baseline","pilot","control","bootstrap","regression","economics"]},indent=2,ensure_ascii=False))
if __name__=="__main__":main()
