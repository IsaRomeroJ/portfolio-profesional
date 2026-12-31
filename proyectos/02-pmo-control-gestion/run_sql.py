"""Independent SQLite verification, importing the exported CSV files."""
from pathlib import Path
import csv,sqlite3,json,math
root=Path(__file__).resolve().parent
db=sqlite3.connect(":memory:")
tables={
 "dim_project":{"project_id","project_name","program","program_name","owner_role","start_month","baseline_finish","actual_finish_observed"},
 "fact_snapshot":{"month","project_id","program","status"},
 "fact_monthly_flow":{"month","project_id","program"},
 "fact_risk":{"month","risk_id","project_id","program","category","owner_role","response"},
 "fact_milestone":{"milestone_id","project_id","program","milestone","baseline_month","actual_month_observed"},
 "forecast_backtest":{"project_id","program","snapshot_month","finish_month"},
 "forecast_eac":{"project_id","program","snapshot_month","forecast_cut"},
}
for table,text_cols in tables.items():
    with (root/(table+".csv")).open(encoding="utf-8",newline="") as f:
        reader=csv.DictReader(f);columns=reader.fieldnames
        db.execute("CREATE TABLE "+table+" ("+",".join(c+(" TEXT" if c in text_cols else " REAL") for c in columns)+")")
        vals=[[None if r[c]=="" else r[c] if c in text_cols else float(r[c]) for c in columns] for r in reader]
        db.executemany("INSERT INTO "+table+" VALUES ("+",".join("?" for _ in columns)+")",vals)
db.executescript((root/"analisis.sql").read_text(encoding="utf-8"));db.row_factory=sqlite3.Row
summary=json.loads((root/"validation.json").read_text(encoding="utf-8"))
latest=dict(db.execute("SELECT * FROM v_portfolio_cut WHERE month='2026-12'").fetchone())
for k,v in latest.items():
    if k!="month":assert math.isclose(v,summary["latest"][k],rel_tol=1e-10,abs_tol=1e-7),(k,v)
different=db.execute("""SELECT COUNT(*) FROM fact_snapshot s JOIN v_ledger l USING(month,project_id,program)
 WHERE s.pv_clp<>l.pv_clp OR s.ev_clp<>l.ev_clp OR s.ac_clp<>l.ac_clp""").fetchone()[0];assert different==0
bad=db.execute("""SELECT COUNT(*) FROM fact_snapshot s LEFT JOIN (
 SELECT month,project_id,SUM(score>=15) AS n FROM fact_risk GROUP BY month,project_id) r USING(month,project_id)
 WHERE s.high_risks<>COALESCE(r.n,0)""").fetchone()[0];assert bad==0
bad=db.execute("""SELECT COUNT(*) FROM fact_snapshot s JOIN (
 SELECT month,project_id,SUM(milestone_status='Vencido') AS n FROM v_milestone_cut GROUP BY month,project_id
 ) m USING(month,project_id) WHERE s.overdue_milestones<>m.n""").fetchone()[0];assert bad==0
scores=dict(db.execute("SELECT * FROM v_backtest_scores").fetchone())
assert math.isclose(scores["mae_baseline"],summary["forecast_model"]["scores"]["baseline"]["mae_ratio"],rel_tol=1e-9)
assert math.isclose(scores["mae_ridge"],summary["forecast_model"]["scores"]["ridge"]["mae_ratio"],rel_tol=1e-9)
print("PASS: portfolio aggregates, 921 snapshots vs flow ledger, risks, milestones, score holdout.")
print(json.dumps(latest,ensure_ascii=False,indent=2))
print(json.dumps(scores,ensure_ascii=False,indent=2))
