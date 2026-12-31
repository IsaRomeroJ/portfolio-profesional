"""Original, fully synthetic PMO portfolio. Python 3.10+ / NumPy.
No real projects, owners, budgets or performance. All amounts in nominal CLP.
Run: python pmo_analytics.py
"""
from pathlib import Path
import csv, json, sqlite3, math, hashlib
import numpy as np

ROOT=Path(__file__).resolve().parent
SEED=20261230
rng=np.random.default_rng(SEED)
MONTHS=[f"{y}-{m:02d}" for y in range(2023,2027) for m in range(1,13)]
CUT=len(MONTHS)-1
PROGRAMS=[
 ("P01","Infraestructura","Jefatura de ingeniería"),
 ("P02","Excelencia operacional","Jefatura de operaciones"),
 ("P03","Digitalización","Líder de transformación"),
 ("P04","Mantenimiento","Jefatura de mantenimiento"),
 ("P05","Calidad y continuidad","Jefatura de calidad"),
]
NAMES=[
 ["Renovación de servicios auxiliares","Ampliación de capacidad","Modernización de instalaciones","Optimización de canalizaciones"],
 ["Reducción de tiempos de ciclo","Optimización de flujo","Mejora de productividad","Estandarización de operaciones"],
 ["Integración de datos","Automatización de reportabilidad","Plataforma de monitoreo","Trazabilidad digital"],
 ["Plan de confiabilidad","Renovación de equipos","Gestión de mantenimiento mayor","Mejora de disponibilidad"],
 ["Control de calidad operacional","Continuidad de servicio","Sistema de verificación","Mejora de procesos críticos"],
]

def month(i):
    return f"{2023+i//12}-{i%12+1:02d}"
def idx(m):
    return (int(m[:4])-2023)*12+int(m[5:])-1
def ratio(a,b): return a/b if b else None
def spread(total,n):
    # Smooth baseline S-curve: cumulative rounding, totals exact.
    w=np.sin(np.pi*(np.arange(n)+.5)/n)+.42
    cumulative=np.round(np.cumsum(w/w.sum())*total).astype(np.int64); cumulative[-1]=total
    return np.diff(np.r_[0,cumulative]).astype(int).tolist()
def write_csv(name,rows):
    assert rows
    with (ROOT/name).open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def dump(name,obj): (ROOT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding="utf-8")

def generate():
    projects=[];snapshots=[];flows=[];risks=[];milestones=[]
    serial=0
    for st in range(len(MONTHS)):
        for j in range(2):
            serial+=1
            pi=(st*2+j)%len(PROGRAMS)
            program,pname,owner=PROGRAMS[pi]
            pid=f"PR-{serial:03d}"
            priority=int(rng.integers(2,6))
            complexity=int(rng.integers(1,6))
            planned=int(rng.integers(6,14))
            bac=int(rng.integers(110,751))*1_000_000
            # Duration and cost factor are latent simulation parameters, never exported as future facts.
            delay=float(rng.normal(.08+.045*(complexity-3),.20))
            duration=max(4,min(19,round(planned*(1+delay))))
            factor=float(np.clip(rng.normal(1.04+.035*(complexity-3)+.19*max(0,delay),.11),.78,1.46))
            pv_incs=spread(bac,planned);ev_incs=spread(bac,duration)
            actual_cost=[]
            for n,ev_inc in enumerate(ev_incs):
                phase=(n+1)/duration
                unit_factor=max(.63,float(factor+rng.normal(0,.12)+.05*(phase<.3)))
                actual_cost.append(round(ev_inc*unit_factor))
            finish=st+duration-1
            planned_finish=st+planned-1
            project={"project_id":pid,"project_name":NAMES[pi][(serial+st)%4]+" "+str(serial).zfill(2),
              "program":program,"program_name":pname,"owner_role":owner,"priority":priority,"complexity":complexity,
              "start_month":month(st),"baseline_finish":month(planned_finish),"planned_months":planned,
              "bac_clp":bac,"actual_finish_observed":month(finish) if finish<=CUT else ""}
            projects.append(project)
            ev_cum=np.cumsum(ev_incs)
            for k,(name,fraction) in enumerate([("Diseño aprobado",.20),("Adquisiciones liberadas",.50),("Puesta en marcha",.85),("Entrega y cierre",1.)],1):
                p_rel=next(n for n,v in enumerate(np.cumsum(pv_incs)) if v>=bac*fraction-1)
                a_rel=next(n for n,v in enumerate(ev_cum) if v>=bac*fraction-1)
                milestones.append({"milestone_id":f"{pid}-H{k}","project_id":pid,"program":program,"milestone":name,
                  "weight":fraction,"baseline_month":month(st+p_rel),"actual_month_observed":month(st+a_rel) if st+a_rel<=CUT else ""})
            max_flow=min(CUT, max(finish,planned_finish))
            pv=ev=ac=0
            for mi in range(st,max_flow+1):
                off=mi-st
                p_inc=pv_incs[off] if off<planned else 0
                e_inc=ev_incs[off] if off<duration else 0
                cost=actual_cost[off] if off<duration else 0
                pv+=p_inc;ev+=e_inc;ac+=cost
                flows.append({"month":month(mi),"project_id":pid,"program":program,"pv_month_clp":p_inc,
                              "ev_month_clp":e_inc,"ac_month_clp":cost})
                if mi>finish: continue  # baseline flow may continue after early completion, stock view does not.
                cpi=ratio(ev,ac);spi=ratio(ev,pv);closed=mi==finish
                eac=ac if closed else round(bac/cpi)
                # Risk register: ordinal assessment; two observable risk prompts per open project.
                risk_rows=[]
                if not closed:
                    for rcat in ["Plazo","Costo"]:
                        metric=spi if rcat=="Plazo" else cpi
                        likelihood=int(np.clip(round(2+6*max(0,1-metric)+.22*(complexity-3)),1,5))
                        impact=int(np.clip(round((priority+complexity)/2),1,5))
                        score=likelihood*impact
                        response="Reprogramar ruta crítica y dependencias" if rcat=="Plazo" else "Revisar compromisos, variación y costos restantes"
                        risk_rows.append({"month":month(mi),"risk_id":f"{pid}-{rcat.upper()}","project_id":pid,
                                          "program":program,"category":rcat,"likelihood":likelihood,"impact":impact,
                                          "score":score,"owner_role":owner,"response":response})
                    risks.extend(risk_rows)
                overdue=sum(m["project_id"]==pid and m["baseline_month"]<month(mi) and
                            (not m["actual_month_observed"] or m["actual_month_observed"]>month(mi))
                            for m in milestones)
                snapshots.append({"month":month(mi),"project_id":pid,"program":program,"bac_clp":bac,
                    "pv_clp":pv,"ev_clp":ev,"ac_clp":ac,"cpi":round(cpi,8),"spi":round(spi,8),
                    "eac_clp":eac,"etc_clp":eac-ac,"vac_clp":bac-eac,"sv_clp":ev-pv,"cv_clp":ev-ac,
                    "progress":round(ev/bac,8),"plan_progress":round(pv/bac,8),
                    "status":"Cerrado mes" if closed else "En ejecución","overdue_milestones":overdue,
                    "high_risks":sum(r["score"]>=15 for r in risk_rows)})
    snapshots.sort(key=lambda r:(r["month"],r["project_id"]))
    flows.sort(key=lambda r:(r["month"],r["project_id"]))
    risks.sort(key=lambda r:(r["month"],r["project_id"],r["category"]))
    return projects,snapshots,flows,risks,milestones

def aggregate(rows):
    fields=["bac_clp","pv_clp","ev_clp","ac_clp","eac_clp","etc_clp","vac_clp","sv_clp","cv_clp","overdue_milestones","high_risks"]
    a={f:sum(r[f] for r in rows) for f in fields}
    a.update(projects=len(rows),active=sum(r["status"]=="En ejecución" for r in rows),closed=sum(r["status"]=="Cerrado mes" for r in rows),
             cpi=ratio(a["ev_clp"],a["ac_clp"]),spi=ratio(a["ev_clp"],a["pv_clp"]),
             progress=ratio(a["ev_clp"],a["bac_clp"]),plan_progress=ratio(a["pv_clp"],a["bac_clp"]),
             eac_variance=ratio(a["eac_clp"]-a["bac_clp"],a["bac_clp"]))
    return a

def predictive(projects,rows):
    by={}
    for r in rows: by.setdefault(r["project_id"],[]).append(r)
    features=[];operational=[]
    for p in projects:
        hist=by[p["project_id"]]
        mid=next((r for r in hist if r["plan_progress"]>=.50 and r["status"]=="En ejecución"),None)
        if not mid: continue
        # Only known at the fixed mid-baseline point; never use actual finish/duration as a feature.
        x=[mid["cpi"],mid["spi"],mid["progress"],mid["plan_progress"],p["planned_months"],
           p["complexity"],p["priority"]]+[float(p["program"]==a[0]) for a in PROGRAMS[1:]]
        evidence={"project_id":p["project_id"],"program":p["program"],"snapshot_month":mid["month"],
                  "bac":p["bac_clp"],"x":x,"baseline_ratio":1/mid["cpi"]}
        if p["actual_finish_observed"]:
            final=hist[-1]
            features.append({**evidence,"finish_month":p["actual_finish_observed"],"actual_ratio":final["ac_clp"]/p["bac_clp"]})
        elif hist[-1]["month"]==MONTHS[-1]:
            operational.append(evidence)
    train=[r for r in features if r["finish_month"]<"2026-01"]
    test=[r for r in features if r["snapshot_month"]>="2026-01" and r["finish_month"]<="2026-12"]
    assert len(train)>=20 and len(test)>=8
    assert set(r["project_id"] for r in train).isdisjoint(r["project_id"] for r in test)
    def fit(records):
        x=np.array([r["x"] for r in records]);y=np.array([r["actual_ratio"] for r in records])
        mu=x.mean(0);sd=x.std(0);sd[sd==0]=1
        z=np.column_stack([np.ones(len(x)),(x-mu)/sd])
        penalty=np.eye(z.shape[1])*4;penalty[0,0]=0
        beta=np.linalg.solve(z.T@z+penalty,z.T@y)
        return mu,sd,beta
    def pred(m,x):
        mu,sd,b=m
        return max(.25,float(b[0]+((np.array(x)-mu)/sd)@b[1:]))
    fitted=fit(train)
    out=[{"project_id":r["project_id"],"program":r["program"],"snapshot_month":r["snapshot_month"],
          "finish_month":r["finish_month"],"bac_clp":r["bac"],"actual_ratio":round(r["actual_ratio"],8),
          "baseline_ratio":round(r["baseline_ratio"],8),"ridge_ratio":round(pred(fitted,r["x"]),8)} for r in test]
    def score(key):
        err=np.array([r[key]-r["actual_ratio"] for r in out])
        return {"mae_ratio":float(np.mean(abs(err))),"rmse_ratio":float(np.sqrt(np.mean(err**2))),
                "mae_clp":float(np.mean([abs(r[key]-r["actual_ratio"])*r["bac_clp"] for r in out]))}
    scores={"ridge":score("ridge_ratio"),"baseline":score("baseline_ratio")}
    chosen=min(scores,key=lambda k:scores[k]["mae_ratio"])
    residuals=np.array([r["actual_ratio"]-r["ridge_ratio" if chosen=="ridge" else "baseline_ratio"] for r in out])
    lo,hi=np.quantile(residuals,[.1,.9])
    final_model=fit(features)
    forecast=[]
    current={r["project_id"]:r for r in rows if r["month"]==MONTHS[-1]}
    for r in operational:
        cur=current[r["project_id"]]
        modeled=pred(final_model,r["x"]) if chosen=="ridge" else r["baseline_ratio"]
        # The estimate cannot be below cost already incurred at the current cutoff.
        point=max(cur["ac_clp"],round(r["bac"]*modeled))
        low=max(cur["ac_clp"],round(r["bac"]*(modeled+lo)))
        high=max(point,round(r["bac"]*(modeled+hi)))
        forecast.append({"project_id":r["project_id"],"program":r["program"],"snapshot_month":r["snapshot_month"],
            "forecast_cut":"2026-12","bac_clp":r["bac"],"ac_clp":cur["ac_clp"],"evm_eac_clp":cur["eac_clp"],
            "modeled_eac_clp":point,"range_low_clp":min(low,point),"range_high_clp":high})
    return {"train_count":len(train),"test_count":len(test),"train_max_finish":max(r["finish_month"] for r in train),
            "test_min_snapshot":min(r["snapshot_month"] for r in test),"scores":scores,"chosen":chosen,
            "backtest":out,"forecast":forecast,"range_note":"Cuantiles empíricos 10–90% de residuos del holdout; no intervalo predictivo calibrado."}

def verify(projects,rows,flows,risks,milestones,model):
    byid={p["project_id"]:p for p in projects}; rb={(r["month"],r["project_id"]):r for r in rows}
    checks={}
    checks["unique_projects"]=len(byid)==len(projects)
    checks["unique_snapshots"]=len(rb)==len(rows)
    checks["unique_flow"]=len({(r["month"],r["project_id"]) for r in flows})==len(flows)
    checks["snapshot_bounds"]=all(0<=r["ev_clp"]<=r["bac_clp"] and 0<=r["pv_clp"]<=r["bac_clp"] and r["ac_clp"]>0 for r in rows)
    checks["evm_identities"]=all(r["cv_clp"]==r["ev_clp"]-r["ac_clp"] and r["sv_clp"]==r["ev_clp"]-r["pv_clp"]
          and r["vac_clp"]==r["bac_clp"]-r["eac_clp"] and r["etc_clp"]==r["eac_clp"]-r["ac_clp"] and r["eac_clp"]>=r["ac_clp"] for r in rows)
    checks["completed_ev_bac"]=all(r["ev_clp"]==r["bac_clp"] and r["eac_clp"]==r["ac_clp"] for r in rows if r["status"]=="Cerrado mes")
    checks["observed_dates"]=all(not p["actual_finish_observed"] or p["actual_finish_observed"]<=MONTHS[-1] for p in projects) and all(not m["actual_month_observed"] or m["actual_month_observed"]<=MONTHS[-1] for m in milestones)
    checks["risk_scores"]=all(r["score"]==r["likelihood"]*r["impact"] and 1<=r["score"]<=25 and rb[(r["month"],r["project_id"])]["status"]=="En ejecución" for r in risks)
    checks["forecast_temporal"]=model["train_max_finish"]<model["test_min_snapshot"] and len({r["project_id"] for r in model["backtest"]})==model["test_count"]
    # Independent accumulation with SQLite window functions from flow ledger.
    db=sqlite3.connect(":memory:")
    db.execute("CREATE TABLE flow(month TEXT, project TEXT, pv INT,ev INT,ac INT)")
    db.executemany("INSERT INTO flow VALUES(?,?,?,?,?)",[(r["month"],r["project_id"],r["pv_month_clp"],r["ev_month_clp"],r["ac_month_clp"]) for r in flows])
    results=db.execute("""SELECT month,project,SUM(pv) OVER(PARTITION BY project ORDER BY month),SUM(ev) OVER(PARTITION BY project ORDER BY month),SUM(ac) OVER(PARTITION BY project ORDER BY month) FROM flow""").fetchall()
    checks["sql_python_ledger"]=all((p,e,a)==(rb[(m,i)]["pv_clp"],rb[(m,i)]["ev_clp"],rb[(m,i)]["ac_clp"]) for m,i,p,e,a in results if (m,i) in rb)
    db.close()
    assert all(checks.values()),checks
    return checks

def main():
    projects,rows,flows,risks,milestones=generate()
    model=predictive(projects,rows);checks=verify(projects,rows,flows,risks,milestones,model)
    write_csv("dim_project.csv",projects);write_csv("fact_snapshot.csv",rows);write_csv("fact_monthly_flow.csv",flows)
    write_csv("fact_risk.csv",risks);write_csv("fact_milestone.csv",milestones)
    write_csv("forecast_backtest.csv",model["backtest"]);write_csv("forecast_eac.csv",model["forecast"])
    current=aggregate([r for r in rows if r["month"]==MONTHS[-1]])
    summary={"seed":SEED,"cutoff":"2026-12","projects":len(projects),"snapshot_rows":len(rows),"flow_rows":len(flows),
             "risk_rows":len(risks),"milestones":len(milestones),"months":len(MONTHS),"latest":current,
             "forecast_model":{k:v for k,v in model.items() if k not in ("backtest","forecast")},"forecast_eligible":len(model["forecast"]),
             "checks":checks,"files_sha256":{n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in [
                 "dim_project.csv","fact_snapshot.csv","fact_monthly_flow.csv","fact_risk.csv","fact_milestone.csv","forecast_backtest.csv","forecast_eac.csv"]}}
    dump("validation.json",summary)
    # Embed reviewed data; only the cut-month risk register is included for current view? all risk rows are used in filters.
    snapshot={"projects":projects,"programs":[{"id":p[0],"name":p[1],"owner":p[2]} for p in PROGRAMS],"months":MONTHS,
              "rows":rows,"flows":flows,"risks":risks,"milestones":milestones,"model":model,"summary":summary}
    template=ROOT/"dashboard_template.html"
    if template.exists():
        (ROOT/"index.html").write_text(template.read_text(encoding="utf-8").replace("/*__DATA__*/",json.dumps(snapshot,ensure_ascii=False,separators=(",",":"))),encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=False,indent=2))

if __name__=="__main__":main()
