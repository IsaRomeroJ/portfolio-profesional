# Inclusion Intelligence | Gestión de Inclusión Laboral & Mejora Continua

**Proyecto emblemático 04 · Isabel Antonia Romero Juica**

> caso de estudio ficticio. Caso industrial ficticio; cifras, empleadores, solicitudes y resultados fueron generados para este ejercicio. No se atribuyen a ningún empleador real ni constituyen una auditoría legal o una intervención laboral ejecutada.

## Demostración

- [Dashboard interactivo](index.html): control ejecutivo, análisis DMAIC, matriz de acciones y escenario de cuota.
- [Informe técnico](INFORME.md): diagnóstico, normativa de referencia, CTQ, análisis causal, plan piloto, RACI y control.
- [Modelo dimensional, Power Query y medidas DAX](MODELO_BI.md): especificación para reconstrucción en Power BI Desktop; no incluye PBIX.
- [Python](inclusion_analytics.py) · [SQL](analisis.sql) · [Conciliación SQLite](run_sql.py) · [Validación Python](validation.json) · [Validación independiente](sql_validation.json).

![Vista del control ejecutivo](preview_dashboard.png)

[Ver mejora continua DMAIC](preview_dmaic.png) · [Ver plan de control](preview_plan.png)

## Evidencia del caso

5 empresas industriales ficticias (4 dentro del umbral simulado), 36 meses de seguimiento, 180 cortes empresa-mes, 250 registros históricos de dotación, 15 bases anuales y 1.601 solicitudes sintéticas sin datos de personas.

A diciembre de 2026: **2.198 personas de dotación total simulada**, 18 como referencia de contratación directa de las empresas obligadas, 22 elegibles en conjunto, pero **brecha de una persona** en una empresa. Los excedentes de otra empresa no compensan esa brecha. El escenario hipotético de 2% muestra una brecha de 16. El tablero no determina cumplimiento jurídico.

| Indicador (cierres/eventos de cada año) | 2025 | 2026 |
|---|---:|---:|
| Solicitudes cerradas | 528 | 534 |
| Cierres en SLA interno de 10 días calendario | 53,6% | 80,0% |
| Tiempo medio de resolución | 11,84 días | 7,88 días |
| Checks de accesibilidad conformes | 67,7% | 86,9% |
| Cupos de capacitación completados | 69,9% | 91,9% |

Estos cambios **son simulados y fueron incorporados deliberadamente en el generador** para ilustrar la metodología. No demuestran efecto causal ni resultados obtenidos en un puesto laboral.

## Reproducibilidad

Python 3.10+ con biblioteca estándar; SQLite integrado. Sin servidores, dependencias externas ni Excel.

```bash
python inclusion_analytics.py
python run_sql.py
```

El primer comando regenera datos y HTML. El segundo reconstruye las referencias de cuota por empresa y año, los flujos de solicitudes y 180 cortes; concilia resultados con Python. Abrir `index.html` en el navegador después de descargar el repositorio. Los filtros se aplican a las tres vistas y las tablas se exportan a CSV.

| Datos | Grano |
|---|---|
| [dim_employer.csv](dim_employer.csv) | Empresa ficticia |
| [fact_headcount.csv](fact_headcount.csv) | Empresa-mes, noviembre 2022 a diciembre 2026 |
| [fact_annual_quota.csv](fact_annual_quota.csv) | Empresa-año con ventana histórica |
| [fact_adjustment_request.csv](fact_adjustment_request.csv) | Solicitud de proceso ficticia, sin identidad o diagnóstico |
| [fact_inclusion_month.csv](fact_inclusion_month.csv) | Empresa-mes, enero 2024 a diciembre 2026 |

## Competencias demostradas

Gestión de inclusión laboral · Lean Six Sigma DMAIC · gestión de procesos · control de gestión · People Analytics · análisis estadístico · accesibilidad operacional · planificación y gobernanza · Python · SQL · BI · diseño de dashboards.

Las condiciones normativas de referencia del caso ficticio se contrastaron con fuentes oficiales al 30 de diciembre de 2026.

> **Casos de estudio ficticios, con finalidad formativa y demostrativa.** Todos los datos, escenarios, entidades, contratos, indicadores y resultados de los proyectos son sintéticos o simulados para ilustrar metodología y competencias técnicas. No corresponden a empresas, clientes, personas ni intervenciones laborales reales; no contienen información confidencial ni datos personales reales de terceros.

© 2026 Isabel Romero. [Aviso de derechos de autor](../../LICENSE).
