# Workforce Intelligence | People Analytics & control de gestión

**Proyecto emblemático 03 · Isabel Antonia Romero Juica · Portafolio profesional**

> Caso de estudio ficticio y reproducible. Los seis contratos y todos los datos son sintéticos, creados con fines formativos. No representan entidades ni personas reales.

## Demostración

- [Dashboard ejecutivo interactivo](index.html): control de dotación, costos y alertas; reclutamiento y acreditación; proyección de vacantes. Filtros por período y contrato, detalle y exportación CSV del alcance seleccionado.
- [Informe técnico y plan de control](INFORME.md): diagnóstico, estrategia, metodología, resultados, gestión de riesgos, plan de trabajo y límites.
- [Modelo semántico y medidas DAX](MODELO_BI.md): arquitectura para reconstrucción en Power BI Desktop. **No se incluye PBIX nativo en esta versión.**
- [Código Python](people_analytics.py) · [Consultas SQL](analisis.sql) · [Ejecutor SQL](run_sql.py) · [Pruebas y resumen](validation.json).
- [Fact mensual de workforce](fact_workforce_month.csv) · [Vacantes](fact_vacancies.csv) · [Dimensión contrato](dim_contract.csv) · [Backtest temporal](forecast_backtest.csv) · [Pronóstico](forecast_next_month.csv).

### Vista de control ejecutivo

![Dashboard compacto de control de dotación, SLA, costos y alertas por contrato](preview_dashboard.png)

[Ver captura de la vista de analítica predictiva](preview_forecast.png)

## Resultado del escenario simulado

36 meses (enero 2024–diciembre 2026), seis contratos, 1.623 solicitudes de vacante, 216 observaciones contrato-mes. En diciembre de 2026: 802 posiciones activas frente a 842 planificadas (95,2%), 23 de 37 cierres oportunos (62,2%), rotación mensual 6,9%, ausentismo 3,5%, gasto de personal simulado $1.417,6 MM CLP frente a presupuesto $1.482,7 MM CLP.

El modelo Ridge fue evaluado contra un baseline ingenuo del mes anterior en 36 observaciones de julio–diciembre 2026: MAE 1,82 vs 2,44 solicitudes por contrato-mes. Este desempeño de laboratorio no demuestra generalización a una empresa real.

## Reproducción

Requiere Python 3.10+ y NumPy. No requiere conexión, token, datos de empleadores ni servidor web.

```bash
python -m pip install -r requirements.txt
python people_analytics.py
python run_sql.py
```

La primera ejecución regenera los CSV, el archivo de validación y la aplicación HTML autónoma desde [dashboard_template.html](dashboard_template.html). La segunda importa los CSV a SQLite en memoria, crea vistas y comprueba indicadores contra Python. Abrir `index.html` en el navegador (en GitHub se puede descargar el repositorio y abrirlo localmente). No necesita Excel.

## Competencias

Gestión operacional de personas · control presupuestario · Balanced Scorecard · seguimiento de SLA · análisis de desviaciones · modelo dimensional · SQL (JOIN, CTE, ventanas y agregaciones) · Python y validación temporal · Business Intelligence · desarrollo web · gobernanza y automatización de reportabilidad.

El pronóstico se refiere a **demanda agregada de vacantes por contrato**, no a desempeño, elegibilidad, contratación o desvinculación de individuos.

> **Casos de estudio ficticios, con finalidad formativa y demostrativa.** Todos los datos, escenarios, entidades, contratos, indicadores y resultados de los proyectos son sintéticos o simulados para ilustrar metodología y competencias técnicas. No corresponden a empresas, clientes, personas ni intervenciones laborales reales; no contienen información confidencial ni datos personales reales de terceros.

© 2026 Isabel Romero. [Aviso de derechos de autor](../../LICENSE).
