"""PMO planning scenario: reproducible CPM on 96 synthetic projects, 2026-12-31 cut."""
from pathlib import Path
from datetime import date,timedelta
import calendar,csv,json,sqlite3,hashlib,math
ROOT=Path(__file__).resolve().parent
CUT=date(2026,12,31)
def read(n):
    with (ROOT/n).open(encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
def write(n, rows):
    with (ROOT/n).open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def first(m):return date.fromisoformat(m+"-01")
def last(m):
    d=first(m);return d.replace(day=calendar.monthrange(d.year,d.month)[1])
def iso(d):return d.isoformat() if d else ""
# End dates are exclusive inside CPM. Tasks use calendar days (not shifts/workdays).
def cpm(durations,preds):
    es={};ef={};ls={};lf={}
    for k,d in durations.items():
        es[k]=max([ef[p] for p in preds[k]] or [0]);ef[k]=es[k]+d
    finish=max(ef.values())
    for k in reversed(list(durations)):
        succ=[s for s in durations if k in preds[s]]
        lf[k]=min([ls[s] for s in succ] or [finish]);ls[k]=lf[k]-durations[k]
    return es,ef,ls,lf,finish
tasks=["Inicio y definición","Ingeniería de detalle","Permisos y aseguramiento","Compras y contratación","Fabricación / suministro","Ejecución e instalación","Pruebas y puesta en marcha","Entrega y cierre"]
preds={1:[],2:[1],3:[1],4:[2,3],5:[4],6:[5],7:[6],8:[7]}
wbs=["1.1","2.1","2.2","3.1","3.2","4.1","5.1","6.1"]
packages=["Inicio","Diseño","Diseño","Adquisiciones","Adquisiciones","Ejecución","Validación","Cierre"]
shares=[.07,.20,.11,.12,.16,.30,.10,.05]
projects=read("dim_project.csv");snaps=read("fact_snapshot.csv");flows=read("fact_monthly_flow.csv")
latest={r["project_id"]:r for r in snaps if r["month"]=="2026-12"}
schedule=[];summ=[];changes=[];raid=[];edges=[]
for p in projects:
    pid=p["project_id"]; n=int(pid.split("-")[1]); start=first(p["start_month"]); base=last(p["baseline_finish"])
    days=(base-start).days+1
    dur={i:max(1,round(days*shares[i-1])) for i in range(1,9)}
    es,ef,ls,lf,f=cpm(dur,preds);dur[6]+=days-f
    es,ef,ls,lf,f=cpm(dur,preds);assert f==days and min(dur.values())>0
    # Observed end only if known at this as-of date. Otherwise planning scenario deliberately
    # uses the current cost/schedule status, not future observations, and retains a separate estimate.
    obs=last(p["actual_finish_observed"]) if p["actual_finish_observed"] else None
    if obs and obs<=CUT: estimated=obs
    else:
        s=latest.get(pid); spi=float(s["spi"]) if s else 1
        factor=max(.92,min(1.30,1/max(.65,spi)))
        estimated=max(CUT+timedelta(days=7+n%24),start+timedelta(days=round(days*factor)-1))
    fd=(estimated-start).days+1
    actual_dur={i:max(1,round(d*fd/days)) for i,d in dur.items()}
    ae,af,_,_,flen=cpm(actual_dur,preds);actual_dur[6]+=fd-flen
    ae,af,_,_,flen=cpm(actual_dur,preds);assert flen==fd and min(actual_dur.values())>0
    completed=0; late_open=0; critical_open=0
    for i,name in enumerate(tasks,1):
        bs=start+timedelta(days=es[i]);be=start+timedelta(days=ef[i]-1)
        fs=start+timedelta(days=ae[i]);fe=start+timedelta(days=af[i]-1)
        act_s=fs if fs<=CUT else None;act_f=fe if fe<=CUT else None
        progress=100 if act_f else round(min(99,100*((CUT-fs).days+1)/actual_dur[i]),1) if act_s else 0
        state="Cerrada" if act_f else "En ejecución" if act_s else "Pendiente"
        critical=ls[i]-es[i]==0
        completed+=bool(act_f); late_open+=int(not act_f and be<CUT);critical_open+=int(critical and not act_f)
        tid=f"{pid}-T{i:02}"
        schedule.append(dict(project_id=pid,task_id=tid,wbs=wbs[i-1],package=packages[i-1],task=name,owner_role=p["owner_role"],predecessors=";".join(f"{pid}-T{x:02}" for x in preds[i]),baseline_start=iso(bs),baseline_finish=iso(be),duration_days=dur[i],early_start=iso(bs),early_finish=iso(be),late_start=iso(start+timedelta(days=ls[i])),late_finish=iso(start+timedelta(days=lf[i]-1)),float_days=ls[i]-es[i],critical="Sí" if critical else "No",actual_start=iso(act_s),actual_finish=iso(act_f),forecast_start=iso(fs),forecast_finish=iso(fe),progress_pct=progress,status=state,variance_days=(fe-be).days,cutoff=iso(CUT)))
        for pred in preds[i]:edges.append(dict(project_id=pid,predecessor=f"{pid}-T{pred:02}",successor=tid,relationship="FS",lag_days=0))
    delay=(estimated-base).days
    summ.append(dict(project_id=pid,program=p["program_name"],baseline_start=iso(start),baseline_finish=iso(base),forecast_finish=iso(estimated),actual_finish=iso(obs if obs and obs<=CUT else None),duration_days=days,delay_days=delay,completed_tasks=completed,total_tasks=8,overdue_open_tasks=late_open,critical_open_tasks=critical_open,cutoff=iso(CUT)))
    if pid in latest:
        s=latest[pid]; typ="Reprogramación de plazo" if delay>0 else "Verificación de línea base"
        # Requests are fictional alternatives, not approved changes or changes to BAC/actuals.
        changes.append(dict(change_id=f"CR-{n:03}",project_id=pid,requested_at="2026-12-15",category=typ,description="Evaluar secuencia de paquetes y disponibilidad de recursos",impact_days=max(0,delay),impact_cost_clp=max(0,round(int(s["eac_clp"])-int(s["bac_clp"]))),status="En evaluación" if delay>0 else "Sin cambio aprobado",owner_role=p["owner_role"],decision="Revisar escenarios; no modificar la línea base hasta aprobación"))
        if delay>0 or int(s["high_risks"])>0 or int(s["overdue_milestones"])>0:
            raid.append(dict(item_id=f"RAID-{n:03}",project_id=pid,type="Riesgo de plazo" if delay>0 else "Riesgo de ejecución",description="Revisión de ruta crítica y restricciones del proyecto",priority="Alta" if delay>20 or int(s["high_risks"])>0 else "Media",owner_role=p["owner_role"],due="2027-01-15",action="Validar dependencias, fechas y plan de recuperación",status="Abierto"))
write("fact_schedule.csv",schedule);write("fact_dependency.csv",edges);write("fact_project_plan.csv",summ);write("fact_change.csv",changes);write("fact_raid.csv",raid)
# Independent SQLite cross-check: every FS predecessor ends strictly before successor starts.
db=sqlite3.connect(":memory:")
for name,rows in [("schedule",schedule),("edges",edges),("plan",summ)]:
    db.execute(f"CREATE TABLE {name} ({','.join('['+k+']' for k in rows[0])})");db.executemany(f"INSERT INTO {name} VALUES ({','.join('?' for k in rows[0])})", [tuple(row.values()) for row in rows])
q=lambda sql:db.execute(sql).fetchone()[0]
checks={
 "unique_tasks":len({r["task_id"] for r in schedule})==len(schedule),
 "fs_baseline":q("SELECT count(*) FROM edges e JOIN schedule a ON a.task_id=e.predecessor JOIN schedule b ON b.task_id=e.successor WHERE a.baseline_finish>=b.baseline_start")==0,
 "fs_forecast":q("SELECT count(*) FROM edges e JOIN schedule a ON a.task_id=e.predecessor JOIN schedule b ON b.task_id=e.successor WHERE a.forecast_finish>=b.forecast_start")==0,
 "critical_float":all((r["float_days"]==0)==(r["critical"]=="Sí") for r in schedule),
 "baseline_matches_project":q("SELECT count(*) FROM plan p JOIN schedule s ON s.project_id=p.project_id AND s.wbs='6.1' WHERE s.baseline_finish<>p.baseline_finish")==0,
 "forecast_matches_project":q("SELECT count(*) FROM plan p JOIN schedule s ON s.project_id=p.project_id AND s.wbs='6.1' WHERE s.forecast_finish<>p.forecast_finish")==0,
 "actual_no_future":all(not r["actual_finish"] or r["actual_finish"]<=iso(CUT) for r in schedule),
 "no_negative_float":all(r["float_days"]>=0 for r in schedule),
 "plan_count":len(summ)==96 and len(schedule)==768
}
assert all(checks.values()),checks
summary={"cutoff":iso(CUT),"projects":len(projects),"tasks":len(schedule),"dependencies":len(edges),"change_requests":len(changes),"raid_items":len(raid),"checks":checks,"files_sha256":{n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in ["fact_schedule.csv","fact_dependency.csv","fact_project_plan.csv","fact_change.csv","fact_raid.csv"]}}
(ROOT/"planning_validation.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
# Embed a compact portable data snapshot for the HTML planning dashboard.
data={"projects":projects,"tasks":schedule,"plans":summ,"changes":changes,"raid":raid,"flows":flows,"snapshot":snaps}
template=(ROOT/"planning_template.html").read_text(encoding="utf-8")
(ROOT/"planificacion.html").write_text(template.replace("__DATA__",json.dumps(data,ensure_ascii=False,separators=(",",":")).replace("</","<\\/")),encoding="utf-8")
print(json.dumps(summary,ensure_ascii=False,indent=2))
