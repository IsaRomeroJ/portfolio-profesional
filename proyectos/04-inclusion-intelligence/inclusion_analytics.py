"""Reproduce a fictional employer-level inclusion and DMAIC case; Python 3.10+, standard library."""
from pathlib import Path
from datetime import date, timedelta
import calendar, csv, json, math, random, statistics

ROOT = Path(__file__).resolve().parent
R = random.Random(20261230)
END = date(2026, 12, 31)
EMPLOYERS = [
    ("E01", "Servicios industriales A", 820, 14),
    ("E02", "Operaciones y mantenimiento B", 540, 11),
    ("E03", "Laboratorio y calidad C", 330, 8),
    ("E04", "Infraestructura D", 210, 7),
    ("E05", "Servicios técnicos E", 74, 4),
]
CAUSES = ["Coordinación y responsables", "Información/documentación", "Proveedores y compras",
          "Accesibilidad física", "Accesibilidad digital"]
OWNERS = {"Coordinación y responsables":"Gestión de personas",
          "Información/documentación":"Gestoría de inclusión",
          "Proveedores y compras":"Abastecimiento",
          "Accesibilidad física":"Infraestructura",
          "Accesibilidad digital":"Tecnología"}
SLA = 10 # calendar days; fictional internal target, not a legal deadline

def mon(d): return d.strftime("%Y-%m")
def month_seq(start, end):
    y,m=start
    while (y,m)<=end:
        yield f"{y:04d}-{m:02d}"
        y,m=(y+1,1) if m==12 else (y,m+1)
def last(key):
    y,m=map(int,key.split("-")); return date(y,m,calendar.monthrange(y,m)[1])
def write_csv(name, rows):
    with (ROOT/name).open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
def ratio(n,d): return n/d if d else None
def med(vals): return round(statistics.median(vals),2) if vals else None

months=list(month_seq((2024,1),(2026,12)))
head=[]; lookup={}
for eid,name,base,volume in EMPLOYERS:
    for j,key in enumerate(month_seq((2022,11),(2026,12))):
        v=max(30, round(base*(1+0.002*j)+R.gauss(0,base*.025)))
        head.append(dict(employer=eid,month=key,headcount=v))
        lookup[eid,key]=v
annual=[]; annual_lookup={}
for eid,name,base,volume in EMPLOYERS:
    for year in range(2024,2027):
        keys=list(month_seq((year-2,11),(year-1,10)))
        assert len(keys)==12
        s=sum(lookup[eid,k] for k in keys)
        applicable=s>=1200
        a=dict(employer=eid,year=year,window_start=keys[0],window_end=keys[-1],
               months=12,sum_headcount=s,average_headcount=round(s/12,4),
               obligated=int(applicable),quota_1pct=s//1200 if applicable else 0,
               scenario_2pct=s//600 if applicable else 0)
        annual.append(a); annual_lookup[eid,year]=a

requests=[]
for eid,name,base,volume in EMPLOYERS:
    for key in months:
        y,m=map(int,key.split("-"))
        # Intervention is deliberately seeded into the simulation; not evidence of causation.
        improved=y>=2026
        n=max(2,round(R.gauss(volume,2.0)))
        for _ in range(n):
            opened=date(y,m,R.randint(1,calendar.monthrange(y,m)[1]))
            cause=R.choices(CAUSES,weights=[32,25,17,14,12] if not improved else [19,18,23,22,18])[0]
            duration=max(1,round(R.lognormvariate(math.log(7.8 if not improved else 4.9),.60)))
            if cause in ("Proveedores y compras","Accesibilidad física"): duration+=R.randint(1,5)
            if R.random()<(.10 if not improved else .035): duration+=R.randint(9,22)
            c=opened+timedelta(days=duration)
            requests.append(dict(request_id=f"AJ-{len(requests)+1:05d}",employer=eid,
                                 opened=opened.isoformat(),due=(opened+timedelta(days=SLA)).isoformat(),
                                 closed=c.isoformat() if c<=END else "",
                                 category=cause,owner=OWNERS[cause]))

# A deliberate overdue process exception for the last cut, to test escalation.
requests.append(dict(request_id=f"AJ-{len(requests)+1:05d}",employer="E04",
                     opened="2026-12-14",due="2026-12-24",closed="",
                     category="Accesibilidad física",owner=OWNERS["Accesibilidad física"]))

monthly=[]
for eid,name,base,volume in EMPLOYERS:
    subset=[r for r in requests if r["employer"]==eid]
    for j,key in enumerate(months):
        y=int(key[:4]); a=annual_lookup[eid,y]; end=last(key).isoformat()
        hc=lookup[eid,key]
        # Employer-level synthetic direct hires; no personal records, identities, or diagnosis.
        shift=-1.6 if y<2026 else min(1.5,(j-23)*.23-.7)
        eligible=max(0,min(hc,round(a["quota_1pct"]+shift+R.gauss(0,1.15)))) if a["obligated"] else max(0,round(1+R.gauss(0,.5)))
        if key=="2026-12" and eid=="E04":
            eligible=max(0,a["quota_1pct"]-1) # group surplus cannot offset this employer's shortfall
        closed=[r for r in subset if r["closed"] and r["closed"][:7]==key]
        open_end=[r for r in subset if r["opened"]<=end and (not r["closed"] or r["closed"]>end)]
        overdue=[r for r in open_end if r["due"]<end]
        new=[r for r in subset if r["opened"][:7]==key]
        late=[r for r in closed if r["closed"]>r["due"]]
        times=[(date.fromisoformat(r["closed"])-date.fromisoformat(r["opened"])).days for r in closed]
        audit_n=R.randint(20,35)
        audit_pass=sum(R.random()<(0.68 if y<2026 else .87) for _ in range(audit_n))
        training_n=max(5,round(base*.024)+R.randint(-3,3))
        training_done=sum(R.random()<(0.72 if y<2026 else .92) for _ in range(training_n))
        policy=int(y>=2026 or (eid in ("E01","E03") and y>=2025))
        gestor=int(eid in ("E01","E02") or y>=2026 or (eid=="E03" and y>=2025))
        monthly.append(dict(employer=eid,month=key,headcount=hc,obligated=a["obligated"],
          annual_avg=a["average_headcount"],quota=a["quota_1pct"],scenario_quota=a["scenario_2pct"],
          direct_eligible=eligible,gap=max(a["quota_1pct"]-eligible,0) if a["obligated"] else 0,
          scenario_gap=max(a["scenario_2pct"]-eligible,0) if a["obligated"] else 0,
          opened=len(new),closed=len(closed),late=len(late),backlog=len(open_end),overdue=len(overdue),
          turnaround_days_sum=sum(times),turnaround_median=med(times),
          audit_checks=audit_n,audit_pass=audit_pass,training_seats=training_n,training_done=training_done,
          policy_evidence=policy,gestor_evidence=gestor))

def aggregate(rows):
    total=lambda k:sum(r[k] for r in rows)
    obliged=[r for r in rows if r["obligated"]]
    return {"employers":len(rows),"headcount":total("headcount"),
        "obligated":len(obliged),"quota":sum(r["quota"] for r in obliged),
        "direct_eligible":sum(r["direct_eligible"] for r in obliged),
        "gap":total("gap"),"scenario_gap":total("scenario_gap"),
        "covered_employers":sum(r["gap"]==0 for r in obliged),
        "closed":total("closed"),"late":total("late"),"backlog":total("backlog"),"overdue":total("overdue"),
        "sla":ratio(total("closed")-total("late"),total("closed")),
        "mean_days":ratio(total("turnaround_days_sum"),total("closed")),
        "audit_rate":ratio(total("audit_pass"),total("audit_checks")),
        "training_rate":ratio(total("training_done"),total("training_seats"))}
period_comparison={}
for year in (2025,2026):
    rows=[r for r in monthly if r["month"].startswith(str(year))]
    s=aggregate(rows)
    period_comparison[str(year)]={k:s[k] for k in ("closed","late","sla","mean_days","audit_rate","training_rate")}

# Invariants: each cutoff independently reconciles to event facts and annual basis.
for r in monthly:
    assert r["late"]<=r["closed"] and r["overdue"]<=r["backlog"]
    assert r["audit_pass"]<=r["audit_checks"] and r["training_done"]<=r["training_seats"]
    assert r["gap"]==max(r["quota"]-r["direct_eligible"],0)
    assert r["scenario_gap"]>=r["gap"]
    assert r["headcount"]==lookup[r["employer"],r["month"]]
    assert 0<=r["direct_eligible"]<=r["headcount"]
    assert r["quota"]==(annual_lookup[r["employer"],int(r["month"][:4])]["quota_1pct"])
assert len(monthly)==180 and len(head)==250 and len(annual)==15
assert period_comparison["2026"]["sla"]>period_comparison["2025"]["sla"]

employers=[dict(id=e[0],name=e[1]) for e in EMPLOYERS]
write_csv("dim_employer.csv",employers)
write_csv("fact_headcount.csv",head)
write_csv("fact_annual_quota.csv",annual)
write_csv("fact_adjustment_request.csv",requests)
write_csv("fact_inclusion_month.csv",monthly)
validation=dict(synthetic=True,seed=20261230,months=len(months),employers=len(employers),
                headcount_records=len(head),annual_basis_records=len(annual),monthly_records=len(monthly),
                request_records=len(requests),latest=aggregate([r for r in monthly if r["month"]==months[-1]]),
                comparison=period_comparison,checks="Python invariants passed")
(ROOT/"validation.json").write_text(json.dumps(validation,ensure_ascii=False,indent=2),encoding="utf-8")
data=dict(employers=employers,months=months,monthly=monthly,requests=requests,validation=validation,causes=CAUSES)
template=(ROOT/"dashboard_template.html").read_text(encoding="utf-8-sig")
(ROOT/"index.html").write_text(template.replace("__INCLUSION_DATA__",json.dumps(data,ensure_ascii=False,separators=(",",":")).replace("</","<\\/")),encoding="utf-8")
print(json.dumps(validation,ensure_ascii=False,indent=2))
