-- SQLite 3.25+. Tablas cargadas por run_sql.py desde los CSV originales.
-- Una fila por contrato y fin de mes. Nunca sumar stock de dotación entre meses.
CREATE VIEW v_control_contrato AS
SELECT w.*, d.name, d.area,
  1.0 * hc_close / NULLIF(hc_plan,0) AS staffing,
  1.0 * within_sla / NULLIF(filled,0) AS sla,
  1.0 * exits / NULLIF(hc_avg,0) AS turnover,
  1.0 * absence_hours / NULLIF(scheduled_hours,0) AS absence,
  1.0 * accredited / NULLIF(hc_close,0) AS accreditation,
  1.0 * sum_days / NULLIF(filled,0) AS mean_days,
  1.0 * cost_clp / NULLIF(budget_clp,0)-1 AS budget_variance,
  (hc_close < 0.98*hc_plan) + (filled>0 AND within_sla<0.85*filled)
  + (absence_hours>0.04*scheduled_hours) + (exits>0.045*hc_avg)
  + (cost_clp>budget_clp) + (accredited<0.98*hc_close) + (overdue>0) AS alerts
FROM fact_workforce_month w JOIN dim_contract d USING(contract);

CREATE VIEW v_control_mensual AS
SELECT month,
 SUM(hc_close) AS hc_close, SUM(hc_plan) AS hc_plan,
 SUM(hires) AS hires, SUM(exits) AS exits,
 SUM(requests) AS requests, SUM(filled) AS filled, SUM(within_sla) AS within_sla,
 SUM(backlog) AS backlog, SUM(overdue) AS overdue,
 SUM(cost_clp) AS cost_clp, SUM(budget_clp) AS budget_clp,
 1.0*SUM(hc_close)/NULLIF(SUM(hc_plan),0) AS staffing,
 1.0*SUM(within_sla)/NULLIF(SUM(filled),0) AS sla,
 1.0*SUM(exits)/NULLIF(SUM(hc_avg),0) AS turnover,
 1.0*SUM(absence_hours)/NULLIF(SUM(scheduled_hours),0) AS absence,
 1.0*SUM(accredited)/NULLIF(SUM(hc_close),0) AS accreditation,
 1.0*SUM(sum_days)/NULLIF(SUM(filled),0) AS mean_days,
 1.0*SUM(cost_clp)/NULLIF(SUM(budget_clp),0) AS cost_ratio
FROM fact_workforce_month GROUP BY month;

-- Cierres por mes y contrato calculados directamente desde el hecho transaccional.
CREATE VIEW v_cierres_recalculados AS
SELECT substr(close_date,1,7) AS month, contract, COUNT(*) AS filled,
 SUM(CASE WHEN julianday(close_date)-julianday(open_date)<=sla_days THEN 1 ELSE 0 END) AS within_sla,
 SUM(julianday(close_date)-julianday(open_date)) AS sum_days
FROM fact_vacancies WHERE close_date IS NOT NULL
GROUP BY substr(close_date,1,7), contract;

CREATE VIEW v_backlog_recalculado AS
WITH cortes AS (SELECT month, contract, date(month||'-01','start of month','+1 month','-1 day') AS cut FROM fact_workforce_month)
SELECT c.month,c.contract,
 COUNT(v.vacancy_id) AS backlog,
 SUM(CASE WHEN julianday(c.cut)-julianday(v.open_date)>v.sla_days THEN 1 ELSE 0 END) AS overdue
FROM cortes c LEFT JOIN fact_vacancies v ON c.contract=v.contract
 AND v.open_date<=c.cut AND (v.close_date IS NULL OR v.close_date>c.cut)
GROUP BY c.month,c.contract;

CREATE VIEW v_tendencia AS
SELECT month, contract, hc_close, hc_plan, requests, filled,
  hc_close-LAG(hc_close) OVER(PARTITION BY contract ORDER BY month) AS delta_dotacion,
  AVG(requests) OVER(PARTITION BY contract ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS apertura_media_3m,
  SUM(cost_clp-budget_clp) OVER(PARTITION BY contract,substr(month,1,4) ORDER BY month) AS desviacion_acum_anual
FROM fact_workforce_month;

-- MAE por modelo en el período de holdout, sin combinar entrenamiento.
CREATE VIEW v_backtest AS
SELECT contract, COUNT(*) AS n,
 AVG(ABS(actual-ridge)) AS mae_ridge,
 AVG(ABS(actual-naive)) AS mae_naive,
 SUM(ABS(actual-ridge))/NULLIF(1.0*SUM(actual),0) AS wape_ridge
FROM forecast_backtest GROUP BY contract;
