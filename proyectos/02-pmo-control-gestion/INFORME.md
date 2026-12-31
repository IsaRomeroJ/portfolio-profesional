# Informe técnico · PMO Intelligence

**Centro de control estratégico de proyectos, control de gestión y Business Intelligence**  
Isabel Antonia Romero Juica | Proyecto emblemático 02 · caso de estudio ficticio

## Resumen ejecutivo

Una organización ficticia de servicios industriales administra proyectos de infraestructura, excelencia operacional, digitalización, mantenimiento y calidad. Requiere transformar estados de avance, costos, hitos y riesgos en una rutina común de decisión gerencial. El caso propone arquitectura analítica, control de valor ganado, priorización por excepción y un pronóstico de costo final, sin datos reales ni promesas de resultado.

**Corte simulado: diciembre 2026.** 23 proyectos (20 abiertos/en ejecución y tres cerrados durante el mes), BAC $8.671,0 MM CLP, PV $5.223,7 MM CLP, EV $5.008,7 MM CLP y AC $5.667,3 MM CLP. CPI 0,88 y SPI 0,96: la cartera ha obtenido menos valor ganado que el costo incurrido y el valor planificado. CV = −$658,7 MM CLP; SV = −$215,1 MM CLP (valor presupuestado de trabajo, no días). EAC = $10.095,9 MM CLP, +16,4% sobre BAC y VAC = −$1.424,9 MM CLP. Se detectan nueve registros de riesgo altos y cuatro hitos con fecha plan anterior al corte que aún no se entregan.

El diagnóstico no implica que todos los proyectos deban suspenderse o que todo déficit sea recuperable. La prioridad es validar bases, porcentajes de avance objetivo, compromisos, causas de variación y opciones de reestimación, en particular en proyectos tempranos, donde CPI pequeño puede generar EAC volátil.

## 1. Acta, alcance y marco de gobernanza

| Elemento | Definición |
|---|---|
| Problema | Información dispersa de costo, plazo, avance y riesgo; difícil comparabilidad y seguimiento de decisiones. |
| Objetivo | Implementar un control de cartera de proyectos mediante EVM, reportabilidad, gestión de riesgos y forecast reproducible. |
| Sponsor propuesto | Gerencia de Operaciones. |
| Responsable del producto | PMO y Control de Gestión. |
| Alcance | 96 proyectos sintéticos, cinco programas, 48 meses, baseline BAC/PV, avance EV, costo AC, hitos y riesgo. |
| Exclusiones | Ingeniería de detalle, red de precedencias real, órdenes de compra, contabilidad, contratos, pagos, recursos individuales, clientes y certificación PMI. |
| Aceptación | Línea base y corte explícitos, conciliación independiente, reglas de semáforo transparentes, riesgos y responsables, forecast comparable, código reproducible y revisión humana. |

### One Page Strategy / Balanced Scorecard

| Perspectiva | Objetivo estratégico | Indicador | Meta interna ilustrativa | Iniciativa |
|---|---|---|---|---|
| Financiera | Mantener disciplina de costo | CPI; desviación EAC/BAC | CPI ≥1; EAC ≤ BAC | Reestimación ETC, control de cambios y compromisos |
| Cliente / servicio | Entregar capacidad planificada | SPI; hitos vencidos | SPI ≥1; 0 vencidos | Revisión de dependencias, restricciones y entregables |
| Procesos | Controlar la exposición de cartera | Riesgos ordinales altos | 0 sin plan de respuesta | Comité PMO y registro de mitigación |
| Aprendizaje y control | Estandarizar evidencia y previsión | Conciliación y error de forecast | Conciliar el 100% de cortes del caso; comparar baseline | ETL, diccionario, retrospectiva y lecciones aprendidas |

Las relaciones son hipótesis de gestión, no una prueba causal: calidad de información habilita análisis y disciplina de ejecución, que puede contribuir a resultados de servicio y financieros. Los objetivos no constituyen normas universales. 

## 2. Planificación, WBS y control de cambios

Cada proyecto tiene BAC, inicio, duración planificada, fecha de finalización baseline y cuatro hitos ponderados de avance: diseño aprobado (20%), adquisiciones liberadas (50%), puesta en marcha (85%) y entrega/cierre (100%). La curva mensual de valor planificado usa una distribución de esfuerzo suave y suma exactamente el BAC completo de la línea base. La curva de EV simula valor presupuestado del trabajo ejecutado y puede diferir de la del plan; el costo real mensual se deriva del valor ejecutado y una eficiencia sintética variable. Estos constructos no sustituyen la medición física de un proyecto real.

### WBS de referencia y entregables de control

| Paquete de trabajo | Entregable / gate | Dependencia conceptual | Criterio documental antes de avanzar |
|---|---|---|---|
| 1. Inicio y planificación | Acta, presupuesto y línea base | Aprobación sponsor | Alcance, BAC, hitos, riesgos iniciales |
| 2. Diseño | Diseño aprobado | Inicio autorizado | Revisión técnica y registro de aceptación |
| 3. Adquisiciones | Adquisiciones liberadas | Diseño validado | Revisión de disponibilidad y compromisos |
| 4. Ejecución y puesta en marcha | Puesta en marcha | Adquisiciones/control técnico | Validación de avance ganado y pruebas |
| 5. Cierre | Entrega y lecciones aprendidas | Aceptación del alcance | Costo final, documentos y aceptación simulada |

La baseline se mantiene fija para medir diferencias; no se reescribe retroactivamente. Propuesta de procedimiento de cambios: solicitud formal → análisis de alcance/plazo/costo/riesgo → aprobación por comité → nueva versión fechada preservando la anterior → actualización de baseline y comunicación. El caso no calcula ruta crítica CPM ni recursos nivelados porque no dispone de una red de actividades real. Ante alertas de plazo se recomienda analizar dependencias, no inferir días de retraso del SPI.

## 3. Arquitectura de datos y trazabilidad

| Tabla | Grano | Medidas o campos |
|---|---|---|
| dim_project | Proyecto | program, owner, prioridad, complejidad, inicio, fin baseline, BAC, fin observado |
| fact_snapshot | Proyecto × mes, desde inicio hasta cierre observado | BAC/PV/EV/AC acumulados, CPI/SPI, EAC/ETC/VAC, CV/SV, avance, hitos vencidos y riesgos altos |
| fact_monthly_flow | Proyecto × mes de flujo hasta corte | Incrementos PV/EV/AC |
| fact_risk | Riesgo × proyecto × mes abierto | categoría, probabilidad ordinal, impacto ordinal, puntaje, responsable y respuesta |
| fact_milestone | Hito × proyecto | Peso de progreso, mes base y mes logrado observado |
| forecast_backtest | Proyecto cerrado elegible | Mes de evaluación, cierre, BAC y costo/BAC real y estimados |
| forecast_eac | Proyecto activo elegible | Corte, punto medio, BAC, AC, EAC actual, estimación y rango informativo |

El generador usa semilla 20261230 y 48 meses enero 2023–diciembre 2026. Dos proyectos comienzan cada mes, para un total de 96. Simula duración planificada y real, presupuestos de 110 a 750 MM CLP, avance y costo, sin datos personales ni fuentes reales. Las duraciones y costos futuros latentes **no se exportan como hechos observados**. Se incluyen solamente fechas de cierre/hito efectivamente alcanzadas dentro del corte del caso. El corte de la cartera comprende proyectos en ejecución y cerrados durante el mes: los cerrados en meses anteriores no permanecen en el stock operativo.

El flujo mensual sí mantiene el PV de baseline de un proyecto cerrado anticipadamente hasta el término planificado, limitado al corte; EV y AC ocurren solo durante ejecución. Por eso es un hecho independiente del snapshot y permite comparar la ejecución financiera mensual con la línea base completa, sin sumar acumulados.

ETL: generación → llaves, rangos, fechas → cálculo acumulado y control → contraste SQL de ledger → riesgo/hitos → backtest predictivo → archivos con hashes y dashboard. Diciembre 2026 se reconcilia con `run_sql.py` importando los CSV a SQLite. Se verifican 921 snapshots, flujos, riesgos y estados de hitos, no solo los datos de la pantalla inicial.

## 4. Valor ganado: definiciones operativas

| KPI | Fórmula | Lectura |
|---|---|---|
| BAC | Presupuesto base aprobado simulado | Costo presupuestado total del alcance |
| PV | Costo presupuestado del trabajo planificado acumulado al corte | Línea base de valor |
| EV | Costo presupuestado del trabajo ganado acumulado al corte | Valor ganado, no ingresos de venta |
| AC | Costo incurrido acumulado | Consumo real sintético |
| CPI | EV / AC | <1: ineficiencia de costo |
| SPI | EV / PV | <1: atraso en valor de trabajo respecto del plan |
| CV | EV − AC | Desviación de costo en CLP |
| SV | EV − PV | Desviación en valor de trabajo, CLP; no tiempo calendario |
| Avance real | EV / BAC | Progreso presupuestado |
| Avance plan | PV / BAC | Progreso previsto |
| EAC | BAC / CPI (en ejecución); AC (cerrado) | Proyección si se mantiene eficiencia de costo |
| ETC | EAC − AC | Costo restante estimado |
| VAC | BAC − EAC | Negativo indica sobrecosto previsto |

**Agregación:** un único mes de corte; CPI cartera = suma EV / suma AC y SPI = suma EV / suma PV. No promediar CPI/SPI. EAC cartera = suma EAC por proyecto; no equivale necesariamente a BAC cartera / CPI cartera. Si no hay denominador, se informa ausencia de dato. No sumar stocks acumulados entre meses. La página de flujos muestra los incrementos de PV, EV y AC por mes, ampliables por programa o proyecto.

### Semáforo de gestión

- Cerrado: alcanzó EV = BAC y EAC = AC al corte, sujeto a cierre administrativo en una implementación real.
- Crítico: proyecto abierto con CPI <0,90 o SPI <0,90 o al menos un riesgo alto o hito vencido.
- Atención: abierto sin señal crítica, con CPI <1, SPI <1 o EAC > BAC.
- En control: abierto sin esas señales.

El criterio es transparente y ajustable, no umbral de norma ni índice estadístico. Se ordena la matriz por severidad y sobrecosto previsto. La revisión real debe ponderar criticidad del alcance, compromisos externos y materialidad.

## 5. Diagnóstico y ejemplo de decisiones

En diciembre 2026 el déficit de valor ganado frente al costo (CV negativo) y plan (SV negativo) indica necesidad de revisión. La estimación de costo final supera la baseline en aproximadamente $1.424,9 MM CLP. No equivale a una pérdida contable efectiva: es un escenario de continuidad de eficiencia a nivel proyecto.

| Caso ilustrativo | Evidencia simulada | Decisión recomendada |
|---|---|---|
| PR-096 · Optimización de canalizaciones | CPI 0,61, SPI 0,58 y EAC−BAC +$423,4 MM; primer mes del proyecto | Validar avance ganado y costo de arranque, confirmar supuestos antes de escalar proyección; alto riesgo de inestabilidad del estimador temprano |
| PR-094 · Plan de confiabilidad | CPI 0,76, SPI 1,11; EAC−BAC +$193,3 MM | Revisar compromisos y productividad de costo; un SPI favorable no compensa automáticamente el costo |
| PR-069 · Mejora de disponibilidad | CPI 0,80, SPI 0,97 y un hito vencido | Revisar restricciones/hitos y estimación de costo restante con dueño del proyecto |

Las acciones son ejemplos de gobernanza propuestos, no acciones ejecutadas ni evidencia causal. Priorizar materialidad y precisión de medición, comprobar el alcance no terminado y registrar plan de respuesta. Una reserva de contingencia o un cambio de baseline requiere aprobación; no usar el escenario analítico como compromiso financiero.

## 6. Gestión de riesgos e hitos

Por proyecto abierto y mes se generan dos evaluaciones **ordinales** de plazo y costo. Probabilidad e impacto van de 1 a 5, puntaje = producto; alto ≥15, medio 8–14, bajo 1–7. Las evaluaciones se derivan sintéticamente de CPI/SPI, complejidad y prioridad, no de probabilidades calibradas, inspecciones ni incidentes. El mapa muestra conteo de riesgos (no montos de pérdida esperada). Responsable funcional y respuesta figuran en el registro.

Cada hito tiene mes planificado y mes de entrega observado, si existe. Al evaluar un mes anterior, se ocultan entregas posteriores: estado Entregado en plazo/tardío, Vencido (mes plan anterior al corte y aún sin entrega), Por vencer al corte (mes plan igual al corte y aún sin entrega) o Programado. Esto evita confundir un hito entregado tarde con backlog vencido.

### Plan de respuestas

| Señal | Respuesta | Dueño | Cadencia |
|---|---|---|---|
| CPI crítico / EAC sobre BAC | Validar medición, revisar productividad/compromisos, reestimar ETC | Control de Gestión + jefe proyecto | Semanal; revisión mensual oficial |
| SPI crítico o hitos vencidos | Revisar dependencias, restricciones y secuencia de entrega | Planificador + jefe proyecto | Semanal |
| Riesgo alto | Registrar respuesta, dueño, fecha y revisar exposición residual | Dueño del riesgo + PMO | Comité semanal |
| Cambio de alcance | Evaluar impacto y someter a control de cambios | Comité de cartera | Por evento |
| Proyecto cerrado | Conciliar costo y aceptación, lecciones aprendidas | Jefe proyecto + PMO | Al cierre |

## 7. Ciencia de datos · estimación de costo final

Unidad: un proyecto; variable objetivo = costo final observado / BAC del proyecto cerrado. Evaluación al primer snapshot en ejecución con PV/BAC ≥0,50 (punto medio de línea base, no avance efectivo). Predictores disponibles en ese momento: CPI, SPI, EV/BAC, PV/BAC, duración planificada, complejidad, prioridad y programa codificado. Se excluyen duración real final, costo final, fechas futuras y valor ganado posterior.

Modelo: regresión Ridge lineal, estandarización aprendida solo en entrenamiento y penalización L2 fija 4 (intercepto no penalizado). Comparador: EAC clásico de aquel mismo snapshot, equivalente al ratio 1/CPI. División cronológica y disjunta por proyecto: 53 proyectos de entrenamiento con cierre hasta diciembre 2025; 10 de prueba con evaluación y cierre en 2026. No hay mezcla aleatoria, ni proyectos de prueba en entrenamiento.

| Métrica holdout | EAC tradicional | Ridge |
|---|---:|---:|
| MAE costo final/BAC (pp) | 2,53 | 3,03 |
| RMSE costo final/BAC (pp) | 2,99 | 3,76 |
| MAE monetario (MM CLP/proyecto) | 9,0 | 13,0 |

**Resultado:** el benchmark EVM obtuvo menor error en los casos reservados; Ridge no aportó mejora. Se conserva el EAC tradicional al punto medio para el forecast complementario, sin vender un modelo más complejo. Once proyectos activos han alcanzado el punto analítico de PV/BAC ≥50%, por lo que reciben previsión adicional desde ese snapshot. Se compara con el EAC del corte de diciembre, que utiliza CPI más reciente. La estimación complementaria no se permite por debajo del AC ya incurrido.

Rango informativo calculado aplicando cuantiles empíricos 10 y 90% de residuos de la prueba al ratio seleccionado; no es intervalo predictivo calibrado y no debe sumarse como intervalo de cartera. El holdout es pequeño, está condicionado a proyectos finalizados dentro del horizonte y también sirve para escoger modelo; no prueba generalización. Antes de uso real: ampliar cierres observados, agregar criterios de medición física, hacer validación por origen rodante y reserva final, vigilar deriva, documentar sesgo de censoring y comparar con método de gestión de costos de la organización.

### Escenario de sensibilidad de costo restante

El control de forecast incluye una entrada de cambio hipotético de CPI futuro ±15%. Fórmula por proyecto abierto: EAC escenario = AC acumulado + (BAC−EV)/(CPI observado × (1+ajuste)). Cerrados mantienen AC. Con ajuste cero reproduce aproximadamente EAC base (redondeo). Permite evaluar sensibilidad a eficiencia restante sin alterar cifras observadas ni afirmar que el cambio sea viable. No es optimización de inversión, simulación probabilística ni autorización de presupuesto.

## 8. RACI y rutina de gobierno

| Actividad | Sponsor | PMO | Jefe de proyecto | Finanzas/control | Planificador |
|---|---|---|---|---|---|
| Aprobar baseline | A | R | C | C | C |
| Validar avance físico/EV | I | C | A/R | C | R |
| Conciliar AC y BAC | I | C | C | A/R | I |
| Actualizar riesgos | I | A/R | R | C | C |
| Evaluar forecast | I | A/R | C | R | C |
| Aprobar cambio/contingencia | A | R | C | C | C |
| Cierre y lecciones | A | R | R | C | C |

R = ejecuta, A = responsable final, C = consultado, I = informado. Es un modelo conceptual; una organización real debe adaptar roles y evitar duplicidad de A. Ciclo: cierre de datos mensual y conciliación → revisión de variaciones → cola de acciones → comité de cartera → asignación de responsable y fecha → revisión semanal → cierre formal.

### Roadmap propuesto (no implementación ejecutada)

1. Semanas 1–2: entrevistas con sponsor, inventario de sistemas, alcance, baseline y diccionario.
2. Semanas 3–4: ETL, modelo dimensional, pruebas de calidad y conciliación financiera.
3. Semanas 5–6: piloto de EVM, matriz de control, riesgo, hitos y acuerdos de servicio.
4. Semanas 7–8: backtest de forecast, revisión de decisiones, pruebas de usuario y capacitación.
5. Posterior: actualización controlada, baseline versionada, métricas de cierre y mejora continua.

## 9. Fundamentos de formación y privacidad

Se aplican conceptos de las cuatro líneas del Diplomado en Control de Gestión UC (gestión de recursos, calidad, análisis financiero y eficacia operacional), junto con formación en ciencia de datos, Business Intelligence y Lean Six Sigma. El caso, sus datos, visualizaciones y código se desarrollaron con finalidad demostrativa y no corresponden a resultados de entidades reales.

## 10. Entregables y validación

Dashboard web de tres vistas, CSV, generador Python, SQL, validador independiente, documentación de arquitectura BI/DAX y capturas. Las pruebas de integridad están en `validation.json`. Se incluye también el modelo Power BI nativo (PBIX) y el proyecto editable (PBIP). La aplicación HTML es autónoma y comprobable.


## Extensión de planificación avanzada

[Planificación CPM, EDT, Gantt, curvas S y gobierno de cambios](PLANIFICACION.md) amplía el modelo con 768 actividades, 768 dependencias FS, ruta crítica de línea base y un escenario de seguimiento independiente, todos sintéticos. [Dashboard avanzado](planificacion.html) · [Power BI Desktop nativo](PMO_Intelligence.pbix), [fuentes PBIP](PMO_PowerBI_Proyecto.zip) y [verificación observada](powerbi_validation.json).
