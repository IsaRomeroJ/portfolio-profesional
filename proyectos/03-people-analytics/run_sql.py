"""Load CSV data into an in-memory SQLite DB and independently reconcile SQL outputs."""
from pathlib import Path
import csv, sqlite3, json, math
root=Path(__file__).resolve().parent
db=sqlite3.connect(":memory:")
tables={
    "fact_workforce_month":{"month","contract"},
    "fact_vacancies":{"vacancy_id","contract","open_date","date_interview","date_exam","date_docs","close_date","role_family"},
    "dim_contract":{"contract","name","area"},
    "forecast_backtest":{"month","contract"},
    "forecast_next_month":{"month","contract"},
}
for table,textcols in tables.items():
    with (root/(table+".csv")).open(encoding="utf-8",newline="") as f:
        reader=csv.DictReader(f); fields=reader.fieldnames
        db.execute(f"CREATE TABLE {table} ("+",".join(f"{c} "+("TEXT" if c in textcols else "REAL") for c in fields)+")")
        rows=[[None if r[c]=="" else r[c] if c in textcols else float(r[c]) for c in fields] for r in reader]
        db.executemany(f"INSERT INTO {table} VALUES ("+",".join("?" for _ in fields)+")",rows)
db.executescript((root/"analisis.sql").read_text(encoding="utf-8"))
db.row_factory=sqlite3.Row
summary=json.loads((root/"validation.json").read_text(encoding="utf-8"))
latest=dict(db.execute("SELECT * FROM v_control_mensual WHERE month='2026-12'").fetchone())
for k,v in latest.items():
    if k!="month":
        assert math.isclose(v,summary["latest"][k],rel_tol=1e-10,abs_tol=1e-8),(k,v,summary["latest"][k])
bad=db.execute("""SELECT COUNT(*) FROM fact_workforce_month w LEFT JOIN v_cierres_recalculados v USING(month,contract)
WHERE w.filled<>COALESCE(v.filled,0) OR w.within_sla<>COALESCE(v.within_sla,0) OR w.sum_days<>COALESCE(v.sum_days,0)""").fetchone()[0]
assert bad==0
bad=db.execute("""SELECT COUNT(*) FROM fact_workforce_month w JOIN v_backlog_recalculado v USING(month,contract)
WHERE w.backlog<>v.backlog OR w.overdue<>v.overdue""").fetchone()[0]
assert bad==0
mae=db.execute("SELECT AVG(ABS(actual-ridge)), AVG(ABS(actual-naive)) FROM forecast_backtest").fetchone()
assert math.isclose(mae[0],summary["forecast_model"]["scores"]["ridge"]["mae"],rel_tol=1e-9)
assert math.isclose(mae[1],summary["forecast_model"]["scores"]["naive"]["mae"],rel_tol=1e-9)
print("OK: 216 contract-months, independent SQL/Metrics, backlog, and model holdout reconciled.")
print(json.dumps(latest,ensure_ascii=False,indent=2))
print("SQL risk queue:",[dict(x) for x in db.execute("SELECT name,alerts FROM v_control_contrato WHERE month='2026-12' ORDER BY alerts DESC")])
