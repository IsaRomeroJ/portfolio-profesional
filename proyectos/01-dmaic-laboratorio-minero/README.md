# Optimización de un laboratorio minero | DMAIC integral

**Proyecto emblemático del portafolio de Isabel Romero. caso demostrativo.**
Caso demostrativo construido sobre datos sintéticos, no evidencia de un resultado laboral real.

## Explorar
- [Panel ejecutivo y demostración web](index.html)
- [Informe técnico completo](docs/Informe_Tecnico_DMAIC.html)
- [Informe técnico: DMAIC, BSC, AMEF, DOE, SPC, BI y caso económico](docs/Informe_Tecnico_DMAIC.md)
- [Notebook de análisis](notebooks/Analisis_DMAIC.ipynb)
- [Python: generación, ETL, estadística y verificación](src/case_study.py)
- [SQL: vistas, JOIN, CTE, Pareto y control](sql/analisis.sql)
- [Excel: control de gestión, SPC, AMEF y plan de control](excel/Control_Gestion_DMAIC_Laboratorio.xlsx)
- [Base limpia](data/lotes_limpios.csv) y [registro de exclusiones](results/rechazos_etl.csv)
- [Resumen reproducible](results/summary.json) y [pruebas de integridad](results/verificacion.json)

## Ejecutar
Python 3.10 o superior; instalar dependencias con pip install -r requirements.txt.
Ejecutar python src/case_study.py para regenerar CSV, SQLite, resultados y pruebas.
La vista web incorpora el snapshot validado de resultados de esta versión; no necesita conexión. Si se cambia la semilla o código, ejecutar python web/build_dashboard.py para actualizar la app y actualizar las fuentes del Excel de revisión (no se regenera automáticamente).

## Evidencia
98 días, 2 líneas, 2 turnos, 7.176 lotes válidos, 11 registros rechazados intencionalmente. Diseño DMAIC, comparación con línea de referencia, regresión, bootstrap, experimento factorial 2×2, p-chart y análisis de costos. Cálculos replicados en Python y SQL. No contiene datos personales ni información confidencial. Los datos sintéticos no son prueba de eficacia real.

> **Casos de estudio ficticios, con finalidad formativa y demostrativa.** Todos los datos, escenarios, entidades, contratos, indicadores y resultados de los proyectos son sintéticos o simulados para ilustrar metodología y competencias técnicas. No corresponden a empresas, clientes, personas ni intervenciones laborales reales; no contienen información confidencial ni datos personales reales de terceros.

© 2026 Isabel Romero. [Aviso de derechos de autor](../../LICENSE).
