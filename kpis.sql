-- Demostración independiente, compatible con SQLite o PostgreSQL.
-- Cargar demo_data.csv en una tabla reclutamiento con estas columnas:
CREATE TABLE reclutamiento (
    periodo TEXT NOT NULL,
    area TEXT NOT NULL,
    solicitadas INTEGER NOT NULL,
    cubiertas INTEGER NOT NULL,
    en_sla INTEGER NOT NULL,
    dias_totales_cierre INTEGER NOT NULL,
    CHECK (solicitadas >= cubiertas AND cubiertas >= en_sla AND en_sla >= 0),
    CHECK (dias_totales_cierre >= 0)
);
-- Importar el CSV antes de ejecutar las consultas.

SELECT periodo,
       SUM(solicitadas) AS vacantes_solicitadas,
       SUM(cubiertas) AS vacantes_cubiertas,
       ROUND(100.0 * SUM(cubiertas) / NULLIF(SUM(solicitadas), 0), 1) AS cobertura_pct,
       ROUND(100.0 * SUM(en_sla) / NULLIF(SUM(cubiertas), 0), 1) AS sla_pct,
       ROUND(1.0 * SUM(dias_totales_cierre) / NULLIF(SUM(cubiertas), 0), 1) AS dias_medio_cierre
FROM reclutamiento
GROUP BY periodo
ORDER BY periodo;

SELECT periodo, area,
       ROUND(100.0 * cubiertas / NULLIF(solicitadas, 0), 1) AS cobertura_pct,
       solicitadas - cubiertas AS vacantes_pendientes
FROM reclutamiento
ORDER BY periodo, cobertura_pct;
