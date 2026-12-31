-- SQLite. Ejecutado por src/case_study.py sobre datos sintéticos.
CREATE UNIQUE INDEX IF NOT EXISTS ix_batch_id ON lotes(batch_id);
CREATE UNIQUE INDEX IF NOT EXISTS ix_shift_id ON turnos(shift_id);
CREATE INDEX IF NOT EXISTS ix_lotes_fase_linea ON lotes(fase,linea,fecha);
DROP VIEW IF EXISTS v_kpi_fase_linea;
CREATE VIEW v_kpi_fase_linea AS
WITH batch AS (
 SELECT fase,linea,COUNT(*) n,AVG(principal_min) mean_min,
 AVG(sla_ok*1.0) sla,AVG(retrabajo*1.0) rework,SUM(costo_retrabajo_clp) cost
 FROM lotes GROUP BY fase,linea
), shift AS (
 SELECT fase,linea,SUM(plan_min) planned,SUM(run_min) run,
 SUM(ideal_min*lotes) ideal,SUM(lotes) total,SUM(first_pass) good
 FROM turnos GROUP BY fase,linea
)
SELECT batch.*,1.0*run/planned availability,1.0*ideal/run performance,
 1.0*good/total quality,(1.0*run/planned)*(1.0*ideal/run)*(1.0*good/total) oee
FROM batch JOIN shift USING(fase,linea);
DROP VIEW IF EXISTS v_pareto_A;
CREATE VIEW v_pareto_A AS
WITH cnt AS (
 SELECT causa_res,COUNT(*) n FROM lotes
 WHERE linea='A' AND fase='Baseline' AND retrabajo=1 GROUP BY causa_res
)
SELECT causa_res,n,1.0*n/SUM(n) OVER() share,
 1.0*SUM(n) OVER(ORDER BY n DESC,causa_res ROWS UNBOUNDED PRECEDING)/SUM(n) OVER() cumulative
FROM cnt ORDER BY n DESC,causa_res;
DROP VIEW IF EXISTS v_daily;
CREATE VIEW v_daily AS
SELECT fecha,fase,linea,COUNT(*) n,SUM(retrabajo) defectos,
 AVG(retrabajo*1.0) tasa_retrabajo,AVG(sla_ok*1.0) sla,AVG(principal_min) lead_time
FROM lotes GROUP BY fecha,fase,linea;
DROP VIEW IF EXISTS v_quality;
CREATE VIEW v_quality AS
SELECT t.shift_id,t.lotes,COUNT(l.batch_id) observed,t.first_pass,
 SUM(CASE WHEN l.retrabajo=0 THEN 1 ELSE 0 END) observed_first_pass
FROM turnos t LEFT JOIN lotes l USING(shift_id) GROUP BY t.shift_id
HAVING t.lotes<>COUNT(l.batch_id) OR t.first_pass<>SUM(CASE WHEN l.retrabajo=0 THEN 1 ELSE 0 END);
-- Consultas de ejemplo:
-- SELECT * FROM v_kpi_fase_linea ORDER BY fase,linea;
-- SELECT * FROM v_pareto_A;
-- SELECT * FROM v_quality; -- debe devolver cero registros
