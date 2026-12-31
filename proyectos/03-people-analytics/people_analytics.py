"""Original synthetic Workforce Intelligence case. Python 3.10+, numpy.
Run from any directory: python people_analytics.py
No employee records, employer data or external network.
"""
from pathlib import Path
from datetime import date, timedelta
import calendar, csv, json, math, sqlite3, hashlib
import numpy as np

ROOT = Path(__file__).resolve().parent
SEED = 20261230
rng = np.random.default_rng(SEED)
CUTOFF = date(2026, 12, 31)
CONTRACTS = [
    ("C01", "Laboratorio Norte", "Laboratorio", 118, 1450000, 0.040),
    ("C02", "Operaciones Sierra", "Operaciones", 184, 1680000, 0.053),
    ("C03", "Muestreo Central", "Laboratorio", 92, 1320000, 0.060),
    ("C04", "Mantención Cordillera", "Mantención", 138, 1890000, 0.047),
    ("C05", "Logística Desierto", "Logística", 84, 1440000, 0.055),
    ("C06", "Servicios Planta", "Operaciones", 154, 1510000, 0.044),
]
MONTHS = [f"{y}-{m:02d}" for y in range(2024, 2027) for m in range(1,13)]
TARGETS = {"staffing": 0.98, "sla": 0.85, "absence": 0.04, "turnover": 0.045, "accreditation": 0.98, "budget": 1.0}

def start(month):
    return date.fromisoformat(month+"-01")

def end(month):
    d = start(month)
    return d.replace(day=calendar.monthrange(d.year,d.month)[1])

def next_month(month):
    d = start(month)
    return (d.replace(day=28)+timedelta(days=4)).replace(day=1).strftime("%Y-%m")

def write_csv(name, rows):
    assert rows
    with (ROOT/name).open("w", encoding="utf-8", newline="") as f:
        w=csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)

def iso(d): return d.isoformat() if d is not None else ""
def ratio(n,d): return n/d if d else None
def json_dump(name,obj): (ROOT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding="utf-8")

def generate():
    reqs=[]
    # Forecast target: number of requisitions opened per contract and calendar month.
    # Demand profile is seasonal, with differing contract workload and a modest trend.
    for k, month in enumerate(MONTHS):
        first,last=start(month),end(month)
        for i,(cid,name,area,base,wage,attr) in enumerate(CONTRACTS):
            season=1.15+0.28*math.sin(2*math.pi*(first.month-2)/12)+0.14*math.cos(4*math.pi*first.month/12)
            n=max(2, int(rng.poisson(base*attr*season*(1+0.004*k))))
            for _ in range(n):
                d=first+timedelta(days=int(rng.integers(0,(last-first).days+1)))
                # One seat per requisition; milestones are synthetic, strictly ordered.
                complexity=int(rng.choice([0,1,2],p=[.42,.43,.15]))
                duration=max(5,int(round(rng.normal(14+3*complexity+1.4*(i%3)+2*(first.month in [1,2,12]),5.5))))
                c=d+timedelta(days=duration)
                interview=d+timedelta(days=max(1,int(duration*.25)))
                exam=d+timedelta(days=max(2,int(duration*.53)))
                documents=d+timedelta(days=max(3,int(duration*.78)))
                def observed(t): return iso(t) if t<=CUTOFF else ""
                reqs.append({"vacancy_id":f"V{len(reqs)+1:05d}","contract":cid,"open_date":iso(d),
                             "date_interview":observed(interview),"date_exam":observed(exam),
                             "date_docs":observed(documents),"close_date":observed(c),
                             "sla_days":20,"role_family":["Operativa","Técnica","Profesional"][complexity]})
    reqs.sort(key=lambda x:(x["open_date"],x["vacancy_id"]))
    def during(value,month): return bool(value) and value[:7]==month
    monthly=[]
    for i,(cid,name,area,base,wage,attr) in enumerate(CONTRACTS):
        selected=[r for r in reqs if r["contract"]==cid]
        hc=base-6-i
        for k,month in enumerate(MONTHS):
            d=start(month); cut=iso(end(month))
            plan=round(base*(1+0.003*k)+4*math.sin((d.month-2)*2*math.pi/12)+2*(i%3))
            opened=[r for r in selected if during(r["open_date"],month)]
            closed=[r for r in selected if during(r["close_date"],month)]
            ages=[(date.fromisoformat(r["close_date"])-date.fromisoformat(r["open_date"])).days for r in closed]
            backlog=[r for r in selected if r["open_date"]<=cut and (not r["close_date"] or r["close_date"]>cut)]
            overdue=sum((end(month)-date.fromisoformat(r["open_date"])).days>r["sla_days"] for r in backlog)
            opening=hc
            hires=len(closed)
            # Workforce balance: exits are simulated, incl. natural departures and contract redeployment.
            expected=max(1,opening*attr+0.18*(opening+hires-plan))
            exits=min(opening+hires,max(0,int(rng.poisson(expected))))
            hc=opening+hires-exits
            avg=(opening+hc)/2
            hours=round(avg*180)
            abs_rate=float(np.clip(rng.normal(.031 + .005*(i%3)+.006*(d.month in [6,7,8]),.012),.008,.09))
            absent=round(hours*abs_rate)
            overtime=round(max(0,rng.normal(avg*(4.4+2*(hc<plan)),avg*1.5)))
            budget=round(plan*wage*(1+0.0015*k)*1.06)
            expense=round(avg*wage*(1+0.0015*k)+overtime*wage/180*1.5)
            valid=max(0,hc-int(rng.binomial(hc,0.018+0.006*(i%3))))
            stage={"screening":0,"interview":0,"exam":0,"docs":0}
            for r in backlog:
                if r["date_docs"] and r["date_docs"]<=cut: stage["docs"]+=1
                elif r["date_exam"] and r["date_exam"]<=cut: stage["exam"]+=1
                elif r["date_interview"] and r["date_interview"]<=cut: stage["interview"]+=1
                else: stage["screening"]+=1
            monthly.append({"month":month,"contract":cid,"hc_open":opening,"hc_plan":plan,"hires":hires,
                            "exits":exits,"hc_close":hc,"hc_avg":avg,"scheduled_hours":hours,"absence_hours":absent,
                            "overtime_hours":overtime,"cost_clp":expense,"budget_clp":budget,"accredited":valid,
                            "requests":len(opened),"filled":len(closed),"within_sla":sum(a<=20 for a in ages),
                            "sum_days":sum(ages),"backlog":len(backlog),"overdue":overdue,**stage})
    monthly.sort(key=lambda r:(r["month"],r["contract"]))
    return reqs,monthly

def metrics(rows):
    fields=["hc_open","hc_plan","hires","exits","hc_close","hc_avg","scheduled_hours","absence_hours","overtime_hours",
            "cost_clp","budget_clp","accredited","requests","filled","within_sla","sum_days","backlog","overdue",
            "screening","interview","exam","docs"]
    a={f:sum(r[f] for r in rows) for f in fields}
    a.update(staffing=ratio(a["hc_close"],a["hc_plan"]),sla=ratio(a["within_sla"],a["filled"]),
             turnover=ratio(a["exits"],a["hc_avg"]),absence=ratio(a["absence_hours"],a["scheduled_hours"]),
             accreditation=ratio(a["accredited"],a["hc_close"]),mean_days=ratio(a["sum_days"],a["filled"]),
             cost_ratio=ratio(a["cost_clp"],a["budget_clp"]))
    return a

def forecast(rows):
    # Features use only information known at preceding month-end; target is next month openings.
    by={(r["contract"],r["month"]):r for r in rows}
    ids=[c[0] for c in CONTRACTS]
    examples=[]
    def features(cid,i):
        # i indexes target month; prior 3 complete months are observable at cutoff.
        seq=[by[cid,MONTHS[i-j]] for j in (1,2,3)]
        month_num=(i%12)+1
        return [seq[0]["requests"],sum(r["requests"] for r in seq)/3,
                seq[0]["backlog"],seq[0]["hc_plan"]/100,
                math.sin(2*math.pi*month_num/12),math.cos(2*math.pi*month_num/12)]+[float(cid==c) for c in ids[1:]]
    for i in range(3,len(MONTHS)):
        for cid in ids:
            examples.append({"month":MONTHS[i],"contract":cid,"x":features(cid,i),
                             "actual":by[cid,MONTHS[i]]["requests"],"baseline":by[cid,MONTHS[i-1]]["requests"]})
    train=[r for r in examples if r["month"]<"2026-07"]
    test=[r for r in examples if r["month"]>="2026-07"]
    def fit(e):
        x=np.array([r["x"] for r in e]); y=np.array([r["actual"] for r in e],float)
        mu=x.mean(axis=0); sd=x.std(axis=0); sd[sd==0]=1
        z=np.column_stack([np.ones(len(x)),(x-mu)/sd]); penalty=np.eye(z.shape[1])*4;penalty[0,0]=0
        beta=np.linalg.solve(z.T@z+penalty,z.T@y)
        return (mu,sd,beta)
    def pred(model,x):
        mu,sd,beta=model;return max(0,float(beta[0]+((np.array(x)-mu)/sd)@beta[1:]))
    m=fit(train)
    out=[{"month":r["month"],"contract":r["contract"],"actual":r["actual"],"naive":r["baseline"],
          "ridge":round(pred(m,r["x"]),4)} for r in test]
    def scores(key):
        err=np.array([r[key]-r["actual"] for r in out])
        return {"mae":float(np.mean(abs(err))),"rmse":float(np.sqrt(np.mean(err**2))),
                "wape":float(sum(abs(err))/sum(r["actual"] for r in out))}
    # Select lower MAE on fixed holdout for illustrative operational use; no subsequent independent confirmation.
    score={"ridge":scores("ridge"),"naive":scores("naive")}
    chosen=min(score,key=lambda k:score[k]["mae"])
    residuals=np.array([r["actual"]-r[chosen] for r in out])
    low,high=np.quantile(residuals,[.1,.9])
    final=fit(examples)
    forecasts=[]
    for cid in ids:
        p=pred(final,features(cid,len(MONTHS))) if chosen=="ridge" else by[cid,MONTHS[-1]]["requests"]
        forecasts.append({"month":next_month(MONTHS[-1]),"contract":cid,"estimate":round(p,2),
                          "low":round(max(0,p+low),2),"high":round(max(0,p+high),2)})
    return {"train_count":len(train),"test_count":len(test),"train_end":"2026-06","test_start":"2026-07",
            "test_end":"2026-12","scores":score,"chosen":chosen,"test":out,"forecast":forecasts,
            "interval_note":"Rango orientativo por cuantiles 10–90% de residuos del holdout compartido; no intervalo prospectivo calibrado."}

def verify(reqs,rows):
    # independent SQLite aggregation checks reconciliation and key metrics.
    conn=sqlite3.connect(":memory:")
    cols=list(rows[0])
    conn.execute("CREATE TABLE monthly ("+",".join(c+" "+("TEXT" if c in ("month","contract") else "REAL") for c in cols)+", PRIMARY KEY(month,contract))")
    conn.executemany("INSERT INTO monthly VALUES ("+",".join("?"*len(cols))+")",[[r[c] for c in cols] for r in rows])
    conn.execute("CREATE TABLE vacancies (id TEXT PRIMARY KEY, contract TEXT, open_date TEXT, close_date TEXT, sla_days INT)")
    conn.executemany("INSERT INTO vacancies VALUES (?,?,?,?,?)",[(r["vacancy_id"],r["contract"],r["open_date"],r["close_date"] or None,r["sla_days"]) for r in reqs])
    checks={}
    checks["unique_vacancies"]=len({r["vacancy_id"] for r in reqs})==len(reqs)
    checks["unique_month_contract"]=len({(r["month"],r["contract"]) for r in rows})==len(rows)==216
    checks["staff_balance"]=all(r["hc_open"]+r["hires"]-r["exits"]==r["hc_close"] and r["hc_close"]>=0 for r in rows)
    checks["continuity"]=all(a["hc_close"]==b["hc_open"] for cid in [c[0] for c in CONTRACTS] for a,b in zip([r for r in rows if r["contract"]==cid],[r for r in rows if r["contract"]==cid][1:]))
    checks["bounds"]=all(0<=r["within_sla"]<=r["filled"] and 0<=r["overdue"]<=r["backlog"] and 0<=r["accredited"]<=r["hc_close"] and 0<=r["absence_hours"]<=r["scheduled_hours"] and r["budget_clp"]>0 for r in rows)
    checks["pipeline_recon"]=all(sum(r[s] for s in ["screening","interview","exam","docs"])==r["backlog"] for r in rows)
    checks["milestone_order"]=all([r[x] for x in ["open_date","date_interview","date_exam","date_docs","close_date"] if r[x]]==sorted(r[x] for x in ["open_date","date_interview","date_exam","date_docs","close_date"] if r[x]) for r in reqs)
    sql_ok=True
    for r in rows:
        month,c=r["month"],r["contract"]; cut=iso(end(month))
        vals=conn.execute("""SELECT SUM(substr(open_date,1,7)=?),SUM(CASE WHEN substr(close_date,1,7)=? THEN 1 ELSE 0 END),
        SUM(CASE WHEN substr(close_date,1,7)=? AND julianday(close_date)-julianday(open_date)<=sla_days THEN 1 ELSE 0 END),
        SUM(CASE WHEN substr(close_date,1,7)=? THEN julianday(close_date)-julianday(open_date) ELSE 0 END),
        SUM(CASE WHEN open_date<=? AND (close_date IS NULL OR close_date>?) THEN 1 ELSE 0 END)
        FROM vacancies WHERE contract=?""",(month,month,month,month,cut,cut,c)).fetchone()
        sql_ok &= tuple(vals)==tuple(r[f] for f in ["requests","filled","within_sla","sum_days","backlog"])
    checks["sql_python_reconciliation"]=bool(sql_ok)
    conn.close()
    assert all(checks.values()),checks
    return checks

def main():
    reqs,rows=generate(); checks=verify(reqs,rows); model=forecast(rows)
    dim=[{"contract":c[0],"name":c[1],"area":c[2]} for c in CONTRACTS]
    write_csv("fact_vacancies.csv",reqs);write_csv("fact_workforce_month.csv",rows);write_csv("dim_contract.csv",dim)
    write_csv("forecast_backtest.csv",model["test"]);write_csv("forecast_next_month.csv",model["forecast"])
    latest=metrics([r for r in rows if r["month"]==MONTHS[-1]])
    checks["chronological_holdout"]=model["train_end"]<model["test_start"] and model["test_count"]==36
    assert all(checks.values())
    summary={"seed":SEED,"cutoff":iso(CUTOFF),"vacancies":len(reqs),"months":len(MONTHS),"contracts":len(dim),
             "workforce_rows":len(rows),"latest":latest,"forecast_model":{k:v for k,v in model.items() if k not in ["test","forecast"]},
             "checks":checks}
    summary["files_sha256"]={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in ["fact_vacancies.csv","fact_workforce_month.csv","dim_contract.csv","forecast_backtest.csv","forecast_next_month.csv"]}
    json_dump("validation.json",summary)
    snapshot={"contracts":dim,"months":MONTHS,"monthly":rows,"targets":TARGETS,"model":model,"summary":summary}
    template=ROOT/"dashboard_template.html"
    if template.exists():
        (ROOT/"index.html").write_text(template.read_text(encoding="utf-8").replace("/*__DATA__*/",json.dumps(snapshot,ensure_ascii=False,separators=(",",":"))),encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=False,indent=2))

if __name__=="__main__": main()
