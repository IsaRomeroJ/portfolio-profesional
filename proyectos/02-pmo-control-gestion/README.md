# PMO Intelligence | Control de Gestión & Business Intelligence

**Proyecto emblemático 02 · Isabel Antonia Romero Juica**

> caso de estudio ficticio. Caso industrial ficticio construido con datos sintéticos. Los presupuestos, proyectos, riesgos, resultados y responsables funcionales son completamente simulados; no constituyen experiencia institucional ni resultados reales.

## Demostración

- [Dashboard ejecutivo interactivo](index.html): control financiero y valor ganado, matriz de proyectos, mapa de riesgos, control de hitos, previsión de costo final y sensibilidad del CPI futuro.
- [Informe técnico integral](INFORME.md): acta, estrategia, planificación, gobernanza PMO, EVM, metodología predictiva, decisiones, RACI y plan de control.
- [Planificación avanzada CPM y Gantt](planificacion.html) · [Metodología](PLANIFICACION.md) · [Validación CPM](planning_validation.json): EDT de 768 actividades, 768 dependencias, ruta crítica, línea base, curvas S, cambios y RAID de corte fijo.
- [Power BI Desktop nativo (.pbix)](PMO_Intelligence.pbix) · [Proyecto editable PBIP](PMO_PowerBI_Proyecto.zip) · [Instrucciones y pruebas](POWER_BI.md) · [Modelo dimensional y DAX](MODELO_BI.md): 14 tablas, 44 medidas y cuatro páginas nativas, **validadas en Desktop**.
- [Python](pmo_analytics.py) · [SQL](analisis.sql) · [Ejecutor de consultas y conciliación](run_sql.py) · [Validación](validation.json).

### Vista de control ejecutivo

![Dashboard PMO con presupuesto, desempeño EVM y tabla de control de cartera](preview_dashboard.png)

[Ver matriz de riesgos e hitos](preview_risk.png) · [Ver forecast y escenarios](preview_forecast.png) · [Ver Gantt avanzado](preview_planning.png)

![Panel avanzado de planificación](preview_planning.png)

## Evidencia

48 meses de seguimiento (enero 2023 a diciembre 2026), 96 proyectos, cinco programas, 921 cortes proyecto-mes, 961 registros de flujos mensuales, 1.690 evaluaciones de riesgo y 384 hitos. El corte diciembre de 2026 reúne 23 proyectos (20 en ejecución y tres cierres del mes).

En el último corte: BAC $8.671,0 MM CLP, AC $5.667,3 MM CLP, valor ganado $5.008,7 MM CLP, CPI 0,88, SPI 0,96 y EAC $10.095,9 MM CLP. La desviación prevista es +16,4% respecto de la línea base. Nueve riesgos altos y cuatro hitos pendientes con plan en meses anteriores requieren revisión. Son valores sintéticos, no resultados laborales.

El estudio de ciencia de datos compara Ridge contra un benchmark de valor ganado en 10 proyectos de prueba temporal. El benchmark tradicional logró **menor error absoluto medio: 2,53 puntos porcentuales del BAC vs 3,03 de Ridge**. Se conserva el benchmark en esta simulación. Ninguno está validado en operaciones reales.

## Archivos

| Archivo | Contenido |
|---|---|
| [dim_project.csv](dim_project.csv) | Datos maestros, programa, responsable funcional, prioridad y presupuesto base |
| [fact_snapshot.csv](fact_snapshot.csv) | EVM acumulado al cierre, riesgo, hitos, avance y estado |
| [fact_monthly_flow.csv](fact_monthly_flow.csv) | Flujos de PV, EV y AC mensuales |
| [fact_risk.csv](fact_risk.csv) | Registro de riesgos ordinales por corte |
| [fact_milestone.csv](fact_milestone.csv) | Hitos previstos y alcanzados observados |
| [forecast_backtest.csv](forecast_backtest.csv) | Resultados del holdout por proyecto |
| [forecast_eac.csv](forecast_eac.csv) | Previsiones elegibles al último corte |

## Reproducibilidad

Python 3.10+ y NumPy. No requiere conexión, base de terceros, servidor ni Excel.

```bash
python -m pip install -r requirements.txt
python pmo_analytics.py
python run_sql.py
python planificacion.py
python build_powerbi.py
```

El primer programa regenera datos, resultados, validaciones y dashboard a partir de [dashboard_template.html](dashboard_template.html). El segundo reconstruye las vistas SQL directamente desde los CSV y comprueba el corte, los flujos, riesgo, hitos y error de forecast. Abrir `index.html` localmente tras descargar el repositorio; el HTML contiene un snapshot autónomo. Las rutas relativas del modelo Power BI permiten reproducir la preparación de datos por separado.

## Competencias demostradas

Control de gestión · PMO · EVM · planificación de proyectos · gestión presupuestaria · Balanced Scorecard · análisis de desviaciones · riesgo y gobernanza · SQL · Python · estadística predictiva · modelamiento de BI · desarrollo de dashboard.

> **Casos de estudio ficticios, con finalidad formativa y demostrativa.** Todos los datos, escenarios, entidades, contratos, indicadores y resultados de los proyectos son sintéticos o simulados para ilustrar metodología y competencias técnicas. No corresponden a empresas, clientes, personas ni intervenciones laborales reales; no contienen información confidencial ni datos personales reales de terceros.

© 2026 Isabel Romero. [Aviso de derechos de autor](../../LICENSE).
