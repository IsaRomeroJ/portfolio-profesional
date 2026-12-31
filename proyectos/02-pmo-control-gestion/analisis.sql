-- SQLite. Load the exported CSV files using run_sql.py.
-- Snapshot measures must use a single cutoff; flow measures are additive across dates.
CREATE VIEW v_portfolio_cut AS
SELECT month, COUNT(*) AS projects,
 SUM(status='En ejecución') AS active, SUM(status='Cerrado mes') AS closed,
 SUM(bac_clp) AS bac_clp, SUM(pv_clp) AS pv_clp, SUM(ev_clp) AS ev_clp,
 SUM(ac_clp) AS ac_clp, SUM(eac_clp) AS eac_clp, SUM(etc_clp) AS etc_clp,
 SUM(vac_clp) AS vac_clp, SUM(sv_clp) AS sv_clp, SUM(cv_clp) AS cv_clp,
 SUM(overdue_milestones) AS overdue_milestones, SUM(high_risks) AS high_risks,
 SUM(ev_clp)/NULLIF(1.0*SUM(ac_clp),0) AS cpi,
 SUM(ev_clp)/NULLIF(1.0*SUM(pv_clp),0) AS spi,
 SUM(ev_clp)/NULLIF(1.0*SUM(bac_clp),0) AS progress,
 SUM(pv_clp)/NULLIF(1.0*SUM(bac_clp),0) AS plan_progress,
 (SUM(eac_clp)-SUM(bac_clp))/NULLIF(1.0*SUM(bac_clp),0) AS eac_variance
FROM fact_snapshot GROUP BY month;

CREATE VIEW v_control_project AS
SELECT s.*,p.project_name,p.program_name,p.owner_role,p.priority,p.baseline_finish,
 CASE WHEN s.status='Cerrado mes' THEN 'Cerrado'
 WHEN s.cpi<0.90 OR s.spi<0.90 OR s.high_risks>0 OR s.overdue_milestones>0 THEN 'Crítico'
 WHEN s.cpi<1 OR s.spi<1 OR s.eac_clp>s.bac_clp THEN 'Atención'
 ELSE 'En control' END AS traffic_light
FROM fact_snapshot s JOIN dim_project p USING(project_id);

CREATE VIEW v_ledger AS
SELECT month,project_id,program,
 SUM(pv_month_clp) OVER(PARTITION BY project_id ORDER BY month ROWS UNBOUNDED PRECEDING) AS pv_clp,
 SUM(ev_month_clp) OVER(PARTITION BY project_id ORDER BY month ROWS UNBOUNDED PRECEDING) AS ev_clp,
 SUM(ac_month_clp) OVER(PARTITION BY project_id ORDER BY month ROWS UNBOUNDED PRECEDING) AS ac_clp
FROM fact_monthly_flow;

CREATE VIEW v_flow_program AS
SELECT month,program,SUM(pv_month_clp) AS pv_month_clp,
 SUM(ev_month_clp) AS ev_month_clp,SUM(ac_month_clp) AS ac_month_clp
FROM fact_monthly_flow GROUP BY month,program;

CREATE VIEW v_risk_matrix AS
SELECT month,program,likelihood,impact,COUNT(*) AS risks,
 SUM(score>=15) AS high_risks FROM fact_risk GROUP BY month,program,likelihood,impact;

-- Use snapshots to select the relevant project cohort; milestone dates are evaluated as-of cutoff.
CREATE VIEW v_milestone_cut AS
SELECT s.month,s.project_id,m.milestone_id,m.milestone,m.baseline_month,
 CASE WHEN m.actual_month_observed<=s.month THEN m.actual_month_observed ELSE NULL END AS actual_asof,
 CASE WHEN m.actual_month_observed<=s.month THEN
  CASE WHEN m.actual_month_observed<=m.baseline_month THEN 'Entregado en plazo' ELSE 'Entregado tardío' END
 WHEN m.baseline_month<s.month THEN 'Vencido'
 WHEN m.baseline_month=s.month THEN 'Por vencer al corte'
 ELSE 'Programado' END AS milestone_status
FROM fact_snapshot s JOIN fact_milestone m USING(project_id);

CREATE VIEW v_backtest_scores AS
SELECT COUNT(*) AS n, AVG(ABS(actual_ratio-baseline_ratio)) AS mae_baseline,
 AVG(ABS(actual_ratio-ridge_ratio)) AS mae_ridge,
 AVG(ABS(actual_ratio-baseline_ratio)*bac_clp) AS mae_clp_baseline,
 AVG(ABS(actual_ratio-ridge_ratio)*bac_clp) AS mae_clp_ridge
FROM forecast_backtest;

-- Portfolio management: prioritized deviations at the cutoff, with exact values.
CREATE VIEW v_exceptions AS
WITH ordered AS (
 SELECT *,ROW_NUMBER() OVER(PARTITION BY month ORDER BY
  CASE traffic_light WHEN 'Crítico' THEN 3 WHEN 'Atención' THEN 2 WHEN 'En control' THEN 1 ELSE 0 END DESC,
  (eac_clp-bac_clp) DESC) AS queue_rank FROM v_control_project
) SELECT * FROM ordered WHERE traffic_light IN ('Crítico','Atención');
