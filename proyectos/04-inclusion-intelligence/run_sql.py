"""Independent SQLite reconstruction of all annual and monthly aggregates."""
from pathlib import Path
import csv, json, math, sqlite3
P=Path(__file__).resolve().parent
db=sqlite3.connect(":memory:"); db.row_factory=sqlite3.Row
text_cols={"id","name","employer","month","window_start","window_end","request_id","opened","due","closed","category","owner"}
real_cols={"average_headcount","annual_avg","turnaround_median"}
# opened/closed are dates only for adjustment facts; otherwise integer counts.
for table in ("dim_employer","fact_headcount","fact_annual_quota","fact_adjustment_request","fact_inclusion_month"):
    with (P/(table+".csv")).open(encoding="utf-8",newline="") as f:
        v=csv.DictReader(f); cols=v.fieldnames
        types=["REAL" if c in real_cols else "TEXT" if c in text_cols and not (table=="fact_inclusion_month" and c in ("opened","closed")) else "INTEGER" for c in cols]
        db.execute("CREATE TABLE "+table+" ("+",".join(f'"{c}" {t}' for c,t in zip(cols,types))+")")
        for row in v:
            values=[None if row[c]=="" else int(row[c]) if t=="INTEGER" else float(row[c]) if t=="REAL" else row[c] for c,t in zip(cols,types)]
            db.execute("INSERT INTO "+table+" VALUES ("+",".join("?" for _ in cols)+")",values)
db.executescript((P/"analisis.sql").read_text(encoding="utf-8-sig"))
def eq(a,b): return a==b or (isinstance(a,(int,float)) and isinstance(b,(int,float)) and math.isclose(a,b,rel_tol=1e-9,abs_tol=1e-9))
annual=db.execute("SELECT a.*,r.months n,r.sum_headcount calc,r.obligated ob,r.quota q,r.scenario_quota s FROM fact_annual_quota a JOIN annual_rebuilt r USING(employer,year)").fetchall()
assert len(annual)==15
for r in annual:
    assert (r["months"],r["sum_headcount"],r["obligated"],r["quota_1pct"],r["scenario_2pct"])==(r["n"],r["calc"],r["ob"],r["q"],r["s"])
keys=("opened","closed","late","backlog","overdue","turnaround_days_sum","gap","scenario_gap","quota","scenario_quota")
rows=db.execute("SELECT * FROM monthly_rebuilt").fetchall()
assert len(rows)==180
for r in rows:
    orig=db.execute("SELECT * FROM fact_inclusion_month WHERE employer=? AND month=?",(r["employer"],r["month"])).fetchone()
    assert all(eq(r[k],orig[k]) for k in keys),(r["employer"],r["month"])
expected=json.loads((P/"validation.json").read_text(encoding="utf-8"))
latest=dict(db.execute("SELECT * FROM executive_by_month ORDER BY month DESC LIMIT 1").fetchone())
assert all(eq(latest[k],v) for k,v in expected["latest"].items())
comparison={}
for year in ("2025","2026"):
    comp=dict(db.execute("SELECT * FROM dmaic_year WHERE year=?",(year,)).fetchone())
    assert all(eq(comp[k],v) for k,v in expected["comparison"][year].items())
    comparison[year]=comp
out={"sql_checks":"PASS","annual_reference_rows":len(annual),"employer_months":len(rows),"latest":latest,"comparison":comparison}
(P/"sql_validation.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(out,ensure_ascii=False,indent=2))
