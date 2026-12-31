# Informe técnico | Workforce Intelligence

**Control de Gestión de Personas · People Analytics · Ingeniería · Business Intelligence**  
Isabel Antonia Romero Juica · Proyecto 03 del portafolio · caso de estudio ficticio

## 1. Resumen ejecutivo

Una empresa industrial ficticia que presta servicios en seis contratos necesita anticipar brechas de capacidad y monitorear el cumplimiento de compromisos de servicio sin integrar documentación personal al sistema analítico. El caso construye una solución de control de gestión desde datos transaccionales de vacantes hasta un cuadro de mando gerencial y un pronóstico agregado de demanda.

**Corte simulado: diciembre 2026.** Se observan 802 posiciones activas contra 842 planificadas (brecha −40), 62,2% de cierres dentro de 20 días (meta interna propuesta 85%), 25 vacantes pendientes de las que una supera el plazo, ausentismo 3,5% y rotación mensual 6,9%. Los costos simulados ascienden a $1.417,6 MM CLP frente a $1.482,7 MM CLP presupuestados (−4,4%). Estar bajo presupuesto no prueba eficiencia: puede coexistir con un déficit de dotación y una pérdida de capacidad. La primera discusión gerencial debe ser la continuidad del servicio y el costo de la brecha, no la maximización de ahorros.

La proyección agregada para enero 2027 suma aproximadamente 41 aperturas de vacante (40,96 antes del redondeo), con un modelo Ridge evaluado cronológicamente. El pronóstico es ilustrativo y no equivale a una orden de contratación.

## 2. Acta de proyecto y alcance

| Elemento | Definición |
|---|---|
| Problema | Variabilidad en dotación, cierres oportunos y costo laboral; información repartida entre operaciones, R&S y administración. |
| Objetivo | Crear un control mensual reproducible, detectar desviaciones, recomendar responsable y anticipar carga de R&S. |
| Sponsor simulado | Gerencia de Operaciones y Personas. |
| Product owner simulado | Control de Gestión de Personas. |
| Alcance | Seis contratos, 36 meses, solicitudes de una posición, dotación al cierre, horas, costos agregados, acreditación y forecast. |
| Fuera de alcance | Nómina legal, sueldos individuales, licencias o diagnósticos, evaluación de personas, selección y terminación de contratos laborales. |
| Criterio de aceptación | Conciliación de dotación, recálculo SQL, métricas con denominador correcto, filtro coherente, trazabilidad de datos y documentación. |

### SIPOC aplicado

| Proveedores | Entradas | Proceso | Salidas | Clientes internos |
|---|---|---|---|---|
| Operaciones, R&S, contratos, control documental | Plan de dotación, solicitudes y fechas de hitos, horas y presupuesto | Registrar → validar → conciliar → calcular KPI → analizar desvíos → decidir → seguimiento | Tablero, cola de acciones, informe de excepción, pronóstico de demanda | Administradores de contrato, jefatura de RRHH, operaciones y control de gestión |

## 3. Balanced Scorecard y reglas del cuadro de control

Las metas son parámetros ficticios para ilustrar gestión por excepción, no estándares universales, normas legales ni compromisos de empresa.

| Perspectiva | KPI | Fórmula sobre un único mes | Objetivo simulado | Responsable funcional |
|---|---|---|---:|---|
| Operacional | Cobertura de dotación | Dotación al cierre / plan al cierre | ≥98% | Administrador de contrato |
| Servicio interno | SLA de R&S | Cierres ≤20 días / cierres totales del mes | ≥85% | Coordinador R&S |
| Operacional | Backlog vencido | Vacantes abiertas al cierre cuya edad >20 días | 0 | Coordinador R&S |
| Personas | Rotación | Salidas / promedio de dotación inicial y final | ≤4,5% mensual | Jefatura RRHH |
| Personas | Ausentismo | Horas de ausencia / horas programadas | ≤4% | Jefatura de turno |
| Procesos | Acreditación vigente | Posiciones activas acreditadas / posiciones activas al cierre | ≥98% | Control documental |
| Financiera | Desviación de costo | (Costo simulado − presupuesto) / presupuesto | ≤0% | Control de gestión |

Cada incumplimiento suma una alerta. Cero alertas = Controlado; uno a tres = Atención; cuatro a siete = Crítico. Es una regla descriptiva, no un modelo de probabilidad ni taxonomía de seguridad minera. El tablero también muestra altas, bajas, solicitudes, cierres, tiempo promedio y etapas del backlog; los costos y el presupuesto se expresan en pesos chilenos y millones de CLP (MM CLP).

**Grano:** las tasas intercontrato se recalculan con suma de numeradores y denominadores, nunca con promedio simple de porcentajes. Al cambiar de mes, la dotación y backlog son stocks al corte; no se suman los stocks de distintos meses. Solicitudes y cierres en un mes pertenecen a cohortes distintas; el cociente cierres/solicitudes no es conversión de una misma cohorte. Acreditación es indicador agregado de vigencia documental, no prueba de cumplimiento legal.

## 4. Modelo de información y ETL

| Tabla | Grano | Llave / campos |
|---|---|---|
| dim_contract | Contrato ficticio | contract, name, area |
| fact_vacancies | Una vacante de una posición | vacancy_id, contract, open_date, date_interview, date_exam, date_docs, close_date, sla_days, role_family |
| fact_workforce_month | Contrato × mes | month, contract, hc_open, hc_plan, hires, exits, hc_close, hc_avg, horas, costos, acreditadas, solicitudes/cierres/backlog y etapas |
| forecast_backtest | Contrato × mes de prueba | month, contract, actual, naive, ridge |
| forecast_next_month | Contrato × mes pronosticado | month, contract, estimate, low, high |

El generador fija semilla 20261230 y ventana enero 2024 a diciembre 2026. Crea 1.623 solicitudes, una vacante por posición, identificadores ficticios y fechas ordenadas de apertura, entrevistas, exámenes, documentación y cierre. Las fechas posteriores al corte no se registran como observadas. Por período se recuenta la cohorte de apertura, cierres, días acumulados, backlog al final y etapa vigente. Se simulan salidas, manteniendo la identidad de dotación `inicial + altas − bajas = final`. Horas programadas se aproximan como promedio de posiciones × 180; los costos son supuestos agregados de costo por posición y horas extra, no liquidaciones de remuneraciones. Los nombres de contratos son inventados.

Proceso: generación → reglas de integridad (unicidad, balances, rangos, hitos y continuidad) → agregación → recálculo en SQLite → modelamiento temporal → snapshot de dashboard. `validation.json` documenta semilla, métricas, resultados de pruebas y SHA-256 de archivos. `run_sql.py` carga los CSV independientemente de la ejecución original y concilia las vistas.

## 5. Diagnóstico y decisiones de gestión

### Desviaciones del corte

- Cobertura de 95,2%: 40 posiciones de brecha respecto del plan. En Operaciones Sierra la brecha es 8 y existe una vacante vencida; Servicios Planta tiene 10 posiciones de déficit. Debe comprobarse criticidad operativa, no tratar todas las posiciones como equivalentes.
- 23 de 37 cierres en plazo (62,2%). Los 14 cierres tardíos no son las vacantes vencidas actuales; corresponden a una población distinta. Revisar dispersión de tiempos por etapa desde `fact_vacancies.csv`.
- Rotación 56 salidas / 811,5 posiciones promedio (6,9%). No se conocen motivos individuales ni se establece causalidad. Revisar motivos agregados solo cuando exista autorización y tamaño suficiente.
- Ausentismo de 5.127 / 146.070 horas (3,5%). Mantener observación sin usar información médica.
- 782 de 802 posiciones acreditadas: 97,5% y brecha de 20 posiciones en el control documental simulado. Validar estados, fechas de vencimiento y prioridad del servicio.
- La menor ejecución financiera por sí sola no es un resultado favorable: cobertura y nivel de servicio deben ser restricciones de la planificación.

### Hipótesis Lean de la operación de R&S

Planteamiento DMAIC ligero: definir tiempos de cobertura por contrato, medir fechas de hitos y calidad de datos, analizar esperas entre etapas, probar una estandarización de agenda y documentación, controlar SLA y backlog. Hipótesis: espera en exámenes/documentos y coordinación interáreas podría incrementar los plazos. El escenario sintético no prueba una causa real. Para una aplicación real comparar cohortes equivalentes, medir antes/después y controlar cambio de volumen/mezcla; no declarar ahorro sin piloto y contrafactual razonable.

## 6. Ciencia de datos: pronóstico de aperturas

**Target:** cantidad de vacantes abiertas el mes siguiente por contrato. La unidad es contrato-mes, no candidato/empleado. No se estiman atributos personales ni se automatizan decisiones laborales.

Variables observables en el cierre precedente: solicitudes del mes anterior, media de tres meses, backlog previo, plan previo, estacionalidad seno/coseno y contrato (codificación indicadora). Se excluyen cierres futuros, variables del mes objetivo y atributos personales. Ridge lineal con estandarización ajustada solo al entrenamiento; penalización L2 fija 4, intercepto no penalizado. Se recortan conteos pronosticados negativos a cero. Baseline: solicitudes del mes anterior.

| Validación temporal global | Ridge | Baseline |
|---|---:|---:|
| MAE, vacantes/contrato-mes | 1,82 | 2,44 |
| RMSE | 2,33 | 3,13 |
| WAPE | 26,0% | 34,9% |

Entrenamiento abril 2024–junio 2026 (162 observaciones); holdout julio–diciembre 2026 (36 observaciones). Prueba tipo un paso por delante: para cada mes, se usan los tres meses anteriores ya observados a ese corte, incluido el pasado de la ventana de holdout, sin ajustar los parámetros durante la prueba. No se mezcla aleatoriamente el tiempo. Ridge reduce MAE aproximadamente 25,6% frente al baseline en este escenario. Seleccionado por MAE global, se reentrena con todos los períodos observados y pronostica enero 2027. Los cuantiles 10% y 90% de residuos del holdout orientan rangos por contrato; **no constituyen intervalos calibrados o garantía probabilística, ni deben sumarse como intervalos de cartera**. El holdout también sirvió para elegir modelo, por tanto no hay un segundo test independiente.

El resultado es una estimación de carga para programar recursos y capacidad de R&S. No usarlo para negar contratación, asignar personas a turnos o sancionar. Antes de producción se necesitarían datos históricos autorizados, baseline estacional y validación de origen rodante, control de deriva, análisis de errores por volumen y plan de revisión humana.

## 7. Plan de control, riesgos y responsables

| Señal | Acción sugerida | Dueño propuesto | Cadencia / escalamiento |
|---|---|---|---|
| Cobertura bajo objetivo | Revisar plan de posiciones, ingresos y prioridades con operación | Admin. contrato + RRHH | Semanal; elevar si persiste dos cortes |
| Backlog vencido | Revisión de la vacante agregada, asignar fecha de siguiente hito y responsable | R&S | Diario; caso vencido a jefatura |
| SLA bajo meta | Pareto de tiempos por etapa/cohorte y estándar de coordinación | R&S / mejora continua | Semanal |
| Rotación alta | Analizar motivos agregados y capacidad de reemplazo | RRHH | Mensual; mantener confidencialidad |
| Ausentismo alto | Revisar cobertura de turnos y planificación operativa | Operaciones | Semanal; sin diagnósticos |
| Acreditación bajo meta | Conciliar vigencia documental con fuente autorizada | Control documental | Diario; no exponer expedientes |
| Sobrecosto | Revisar desviaciones por volumen, precio y horas extra | Control de gestión | Mensual |
| Error del forecast elevado | Comparar MAE con baseline y revisar deriva | Analítica / planificación | Mensual, revisión humana |

### Roadmap de implementación (propuesta)

1. Semanas 1–2: inventario de fuentes, KPI y dueños; definición de grano, seguridad y autorización.
2. Semanas 3–4: ETL y reconciliación, pruebas de calidad, análisis de datos faltantes.
3. Semanas 5–6: prueba piloto de dashboard y ritual semanal de control; medir usabilidad y acciones cerradas.
4. Semanas 7–8: modelo de pronóstico, comparación con baseline y revisión con usuarios; control de versiones y guía técnica.
5. Posterior: proceso de actualización autorizado, registro de cambios y monitoreo de error. No presentar los plazos del caso como implementación realizada.

## 8. Seguridad, gobernanza y fuentes conceptuales

No se usaron archivos laborales, datos reales de candidatos, identificadores personales ni documentos de terceros. El ejercicio aplica control de gestión, ciencia de datos y Lean Six Sigma a datos sintéticos. Las decisiones reales exigen acceso autorizado, controles de mínimo privilegio, políticas de retención, revisión de sesgos y validación con las áreas responsables.

## 9. Entregables y verificaciones

Dashboard HTML local, generador Python NumPy, consultas y ejecutor SQLite, CSV de dimensiones/hechos y pronósticos, snapshot de validación, README y modelo Power BI/DAX. El tablero es autónomo, no un PBIX. Todos los indicadores usan los CSV generados; las cifras de diciembre se contrastaron con las consultas SQL. Las pruebas no demuestran validez externa ni desempeño en empresas reales.
