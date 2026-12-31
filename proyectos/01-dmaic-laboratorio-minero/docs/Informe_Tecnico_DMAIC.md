# Optimización de un laboratorio minero

**Caso integral de Lean Six Sigma, control de gestión y analítica operacional**  
Isabel Antonia Romero Juica | Proyecto emblemático del portafolio | caso de estudio ficticio  
**Naturaleza:** prototipo elaborado para el portafolio con datos totalmente simulados. No representa una mejora implementada en una empresa real ni resultados de un empleador.

## Resumen ejecutivo

El laboratorio ficticio recibe lotes de muestras minerales, los prepara, inspecciona y libera contra un acuerdo de servicio de 480 minutos. Se propone estandarizar la identificación de muestras, prealistar los insumos, reducir esperas y retroalimentar la calidad mediante gestión visual. Dos líneas comparables permiten ilustrar la evaluación: A recibe la intervención desde la semana 9; B mantiene el proceso de referencia. Se utilizan 98 días, 7.176 lotes válidos y 392 turnos. Se integran DMAIC, SIPOC, VOC/CTQ, Pareto, AMEF, OEE, diseño factorial, regresión, comparación temporal con referencia, control estadístico, Balanced Scorecard y caso económico. Python, SQL, Excel y una aplicación web usan la misma base.

En línea A, el tiempo medio pasa de 488,95 a 386,12 min; SLA de 45,09% a 92,40%; retrabajo de 15,20% a 6,33%; OEE de 53,47% a 65,46%. Seguimiento: SLA 90,36%, retrabajo 4,73% y OEE 66,28%. El diseño del generador incorpora deliberadamente cambios favorables a la intervención, por lo que las cifras sirven para probar el análisis, no para afirmar eficacia laboral ni causalidad en terreno.

## 1. Definir | Acta, estrategia y alcance

| Campo | Definición |
|---|---|
| Problema | Variaciones de entrega y retrabajos consumen capacidad y dificultan planificación. |
| Alcance | Desde recepción/registro de lote hasta liberación. Dos líneas, turnos día/noche, tres clases de muestra. |
| Fuera de alcance | Muestreo en faena, análisis químico, seguridad de planta, resultados de extracción. |
| VOC hipotética | Trazabilidad, liberación oportuna y primera pasada conforme. |
| CTQ principales | Tiempo ingreso–liberación; cumplimiento SLA ≤480 min; proporción de retrabajos. |
| Metas piloto | Lead medio ≤400 min; SLA ≥90%; retrabajo ≤7%; OEE ≥65%; costo retrabajo/lote ≤CLP 1.000. |
| Comparador | Línea B sin intervención; análisis temporal y ajuste por mix. |
| Sponsor propuesto | Jefatura de operaciones; dueña del proceso: supervisión; equipo de calidad, mantenimiento, analítica y control de gestión. |

### SIPOC y mapa de proceso

| Proveedores | Entradas | Proceso | Salidas | Clientes |
|---|---|---|---|---|
| Recepción/logística | Lote, ID, prioridad | Registrar y clasificar | Registro único | Laboratorio |
| Preparación | Equipo, insumos | Cola y preparación | Muestra acondicionada | Calidad |
| Calidad | Especificación, checklist | Inspección, retrabajo si no conforme, reinspección | Primera pasada o retrabajo trazable | Área analítica |
| Control de gestión | Datos de lotes/turnos | Validar, consolidar y reportar | KPI y plan de acción | Jefatura |

Flujo: recepción → registro y prioridad → cola FIFO con urgencias explícitas → preparación → validación → liberación. Un lote no conforme retorna a preparación; sus minutos de retrabajo forman parte del lead time. No se modifica la especificación de calidad para aparentar mayor productividad.

### One Page Strategy y Balanced Scorecard

Objetivo estratégico: servicio confiable y eficiencia de recursos. Iniciativas: estandarización y flujo de preparación, validación de ingreso, gestión de desviaciones. Indicadores de resultado: SLA, retrabajo, tiempo y costo; inductores: disponibilidad, prealistamiento, uso de checklist, entrenamiento. Hipótesis del mapa estratégico: aprendizaje y procedimiento → calidad y flujo → cliente oportuno → costo. Revisión semanal por dueño de proceso y mensual por control de gestión. Las relaciones son hipótesis, no causalidad garantizada.

## 2. Medir | Modelo de datos y línea base

### Plan de medición y aseguramiento

Ventana de 98 días a partir del 1 de julio de 2026. Semanas 1–8: baseline; semanas 9–12: piloto; semanas 13–14: seguimiento. Dos turnos y líneas por día. Se registran tipo, prioridad, defecto, costo y cuatro componentes de duración. En un proyecto real deben definirse eventos, calendario hábil, criterios de no conformidad, tolerancias de reloj y muestreo de registros para contrastar timestamps con la fuente.

La extracción reproduce 7.187 filas iniciales. Se detectan siete duplicados y cuatro filas inválidas insertadas para probar ETL; quedan 7.176 lotes únicos y 392 turnos. Las excepciones se documentan en rechazos_etl.csv. Se comprueba identificador único, categorías, rangos, recálculo de duración y SLA, consistencia de causa/costo, unión a turno y reconciliación de lotes y primera pasada. No se imputan datos inválidos.

### Diccionario operativo

| Variable | Definición |
|---|---|
| batch_id | Llave única de lote sintético. |
| shift_id | Llave de turno; relación N:1 desde lotes. |
| fecha/semana/fase | Fecha simulada, semana 1–14 y etapa de observación. |
| linea/turno/tipo/prioridad | Estratos y covariables observadas. |
| cola_min, preparacion_min, validacion_min, retrabajo_min | Duraciones registradas en minutos. |
| principal_min | Suma de componentes: tiempo ingreso a liberación. |
| retrabajo/causa_res | Indicador 0/1 y causa principal exclusiva. |
| sla_ok | 1 si principal_min ≤480; 0 si supera límite. |
| costo_retrabajo_clp | Retrabajo × CLP 14.500, supuesto uniforme. |
| plan_min/parada_min/run_min | Tiempo programado, parada y marcha por turno. |
| lotes/first_pass/ideal_min | Lotes de turno, primera pasada conforme y ciclo ideal de equipo 17 minutos/lote. |

### Definiciones de KPI

- Lead medio = suma de duración / lotes. P90 = percentil 90 por lote; captura colas largas.
- SLA = lotes con lead ≤480 / totales. Retrabajo = lotes retrabajados / totales. FPY = 1 - retrabajo.
- DPMO demostrativo = retrabajo/lotes × 1.000.000, una única oportunidad binaria por lote. No se estima nivel sigma con desplazamientos arbitrarios ni Cp/Cpk con una sola especificación y proceso multicomponente.
- Disponibilidad = Σ marcha / Σ programado. Rendimiento = Σ ideal × lotes / Σ marcha. Calidad = primera pasada/lotes. OEE = producto de las tres. El ciclo ideal del equipo no es lead end-to-end.
- Costo por lote = Σ costo marginal de retrabajo / lotes. Las tasas se calculan por cocientes de totales, no promedios no ponderados de porcentajes.

### Resultados reproducibles

| Fase/línea | Lotes | Lead medio min | P90 min | SLA | Retrabajo | OEE |
|---|---:|---:|---:|---:|---:|---:|
| Baseline A | 1994 | 488,95 | 579,17 | 45,09% | 15,20% | 53,47% |
| Baseline B | 2026 | 469,16 | 559,60 | 55,87% | 11,80% | 56,51% |
| Piloto A | 1105 | 386,12 | 473,52 | 92,40% | 6,33% | 65,46% |
| Piloto B | 996 | 467,40 | 555,40 | 58,13% | 13,45% | 54,52% |
| Control A | 550 | 390,17 | 478,15 | 90,36% | 4,73% | 66,28% |
| Control B | 505 | 476,00 | 564,42 | 54,06% | 14,46% | 54,64% |

## 3. Analizar | Causa y evidencia estadística

### Pareto e hipótesis

A baseline tiene 303 retrabajos. Etiquetado (107; 35,3%), granulometría (97; 32,0%) y registro incompleto (52; 17,2%) acumulan 84,5%. Se priorizan dichas categorías para diseñar el piloto. Contaminación mantiene alta severidad pese a menor frecuencia. Pareto no prueba la causa de fondo.

Ishikawa conceptual: método (criterios de prioridad y checklist), máquina (paradas y preparación tardía), materiales (variabilidad del tipo), personas (entrenamiento y traspasos), medición (identificación y reloj), entorno (esperas y capacidad variable). Los cinco porqués hipotéticos para etiquetado: identificación incorrecta → registro inconsistente → falta control de entrada → procedimiento no estandarizado → control y responsabilidad no formalizados. En terreno se requieren entrevistas, observación, registros de causa y validación de cada hipótesis.

### Comparación temporal con referencia

La comparación directa A: -102,83 min lead, +47,31 puntos porcentuales SLA, -8,86 pp retrabajo, +11,98 pp OEE. Para separar cambios comunes se emplea diferencia en diferencias de promedios diarios: (A piloto − B piloto) − (A baseline − B baseline), igual ponderación por día (distinta a la ponderación por lotes en panel). Bootstrap: 3.000 remuestreos de días por fase, preservando pares A/B.

| Indicador | DiD diaria | IC bootstrap 95% |
|---|---:|---:|
| Lead medio | -101,54 min | [-108,60; -94,41] |
| Retrabajo | -10,54 pp | [-14,13; -7,06] pp |
| SLA | +45,26 pp | [+40,22; +50,12] pp |

Modelo OLS de 6.121 lotes baseline/piloto: lead = intercepto + línea A + piloto + A×piloto + turno + tipo + prioridad. Interacción -99,68 min; IC normal aproximado 95% [-106,50; -92,87]; errores sandwich agrupados por 84 días; R² 0,324. Limitaciones: solo dos líneas, sin asignación aleatoria a líneas, tendencia paralela no probada, posible autocorrelación y simulación favorable por diseño. Los intervalos describen la variación bajo supuestos simulados, no evidencia causal real. Comparaciones estratificadas por tipo/turno/prioridad deben acompañar decisiones de terreno.

## 4. Mejorar | Contramedidas, DOE y caso económico

| Causa | Contramedida | Verificación propuesta |
|---|---|---|
| Etiquetado | Checklist y doble validación | Tasa de retrabajo por etiqueta |
| Granulometría | Prealistamiento y ajuste de equipo | Tiempo de preparación y conformidad |
| Registro | Campos obligatorios, devolución trazable | Retrabajo por registro |
| Cola | Gestión visual, FIFO y urgencias | Cola, SLA y P90 |
| Paradas | Rutina 5S y mantenimiento | Paradas y OEE |

### Experimento factorial 2×2

120 corridas sintéticas independientes, orden aleatorizado, 30 por celda. Factores checklist (0/1) y prealistamiento (0/1); respuesta tiempo de preparación, no lead total. El ensayo no está mezclado con datos operacionales de lotes.

| Checklist | Prealistamiento | n | Media min |
|---:|---:|---:|---:|
| 0 | 0 | 30 | 119,50 |
| 0 | 1 | 30 | 101,03 |
| 1 | 0 | 30 | 102,63 |
| 1 | 1 | 30 | 83,44 |

Modelo de factores 0/1: checklist en ausencia de staging = -16,87 min; prealistamiento sin checklist = -18,47 min; interacción -0,72 min (IC aproximado [-8,17; 6,73]). Los dos factores muestran reducción simulada; la interacción no se distingue de cero. Los efectos se generan por construcción. Para un ensayo real se debe controlar calidad, tipo de muestra, equipo, turno y bloquear o aleatorizar apropiadamente.

### Caso económico y sensibilidad

Volumen baseline diario A × 250 días = 8.902 lotes/año aproximados. Reducción ajustada 10,54 pp × volumen × costo marginal CLP 14.500 = CLP 13,60 millones brutos anuales ilustrativos. Supuestos: implementación única CLP 3,50 millones, recurring CLP 0,60 millones/año. Neto operativo anual ≈ CLP 13,00 millones; primer año ≈ CLP 9,50 millones; recuperación simple ≈3,23 meses. No incluye impuestos, descuento, curva de adopción, estacionalidad o validación de costos reales. No se monetiza nuevamente el tiempo liberado. El dashboard permite modificar volumen, costo, reducción y costos de implementación/recurrentes para probar escenarios.

### AMEF y recursos

Escala ilustrativa 1–10 para severidad S, ocurrencia O, detección D; NPR=S×O×D. Ejemplos: etiquetas (9×6×5=270), granulometría (7×6×5=210), registros (6×5×6=180), contaminación (10×3×6=180), cola (7×6×5=210). La severidad 10 requiere revisión aunque NPR relativo sea menor. Las puntuaciones post del Excel son estimaciones a validar, no resultados. Respuesta con acción, responsable, fecha, seguimiento y nueva valoración.

### Plan de gestión del proyecto

| Semana | Paquete | Hito |
|---|---|---|
| 1 | Definir | Acta, alcance y CTQ aprobados |
| 2–3 | Medir | Diccionario, reglas DQ, reconciliación y baseline |
| 4–5 | Analizar | Pareto, causas verificables y análisis contrastado |
| 6 | Mejorar | DOE y priorización |
| 7–10 | Piloto | Registro diario, calidad y SLA |
| 11–12 | Control | Dueño, plan y transferencia |

Cronograma propuesto separado de las 14 semanas ficticias. RACI: sponsor aprueba recursos; supervisión ejecuta piloto; calidad valida CTQ y AMEF; mantenimiento valida equipo; analítica integra y controla datos; control de gestión revisa KPI y supuestos económicos.

## 5. Controlar | SPC, BSC y seguimiento

### Gráfico p

Proporción binaria de retrabajo, línea A, subgrupos diarios variables. Centro ponderado p̄ = 303/1.994 = 15,20%; UCL=min(1,p̄+3√(p̄(1−p̄)/n)); LCL=max(0,p̄−3√(p̄(1−p̄)/n)). Se conservan límites baseline para evaluar piloto/seguimiento. Los límites son límites estadísticos, no metas.

Cero observaciones fuera de 3σ en A durante 98 días. El tamaño diario hace LCL frecuentemente cero y reduce sensibilidad a mejora. Racha máxima bajo centro: 5 baseline, 25 piloto, 14 seguimiento. Una regla previamente definida de ocho puntos consecutivos del mismo lado amerita investigar cambio de nivel; no se afirma estabilidad ni se recalculan límites automáticamente. En terreno revisar independencia, sobredispersión, integridad de medición y persistencia.

### Tablero y plan de control

| Perspectiva | KPI | Meta | Responsable | Respuesta |
|---|---|---|---|---|
| Cliente | SLA | ≥90% | Supervisión | Revisar cola y prioridad |
| Procesos | Lead | ≤400 min | Operaciones | Descomponer etapas |
| Procesos | Retrabajo | ≤7% | Calidad | Investigación y p-chart |
| Procesos | OEE | ≥65% | Mantenimiento | Análisis A/P/Q |
| Finanzas | Costo retrabajo/lote | ≤CLP 1.000 | Control de gestión | Reconciliación mensual |
| Aprendizaje | Checklist/formación | 100% propuesto | Calidad/capacitación | Verificación semanal |

En seguimiento ficticio A los agregados cumplen metas; eso no prueba cumplimiento cada día o subgrupo. Autorizar escalamiento real solo tras evidencia, calidad y seguridad, análisis financiero validado, aceptación de dueño y actualización controlada de procedimientos.

## 6. Arquitectura, reproducibilidad y controles

Flujo: datos sintéticos → ETL Python → lotes limpios y turnos → KPI, Pareto, bootstrap, OLS, DOE y SPC → SQLite/vistas SQL → verificaciones → CSV y JSON → aplicación web autónoma y Excel. Relación lógica turnos.shift_id PK ← lotes.shift_id FK; lotes.batch_id llave única. SQL usa índices, CTE, JOIN, GROUP BY y ventana acumulada; la vista v_quality comprueba reconciliación por turno. Python genera los resultados con semilla 82026 y prueba concordancia con seis grupos fase/línea en SQL. El Excel ofrece resumen, BSC, SPC, AMEF, control y datos diarios; calcula KPI ponderado desde las fuentes. El notebook organiza reproducibilidad, datos, consultas y evaluación.

Ejecutar desde la raíz: Python 3.10+, instalar numpy y pandas mediante requirements.txt, ejecutar python src/case_study.py. Consultar results/verificacion.json. Abrir SQLite local y explorar vistas. El prototipo web muestra un snapshot auditado, opera sin conexión y permite explorar fases/líneas y supuestos. Si se cambia la generación deben actualizarse el Excel y la vista web. El frontend demuestra desarrollo web pero no es un sistema empresarial con API remota y autenticación.

## 7. Fundamentos de formación y límites de divulgación

Se integra la metodología de los cuatro módulos del Diplomado de Control de Gestión UC: metodologías para el control de gestión de recursos; técnicas de gestión de calidad; análisis de estados financieros; eficacia operacional. Se conectan estrategia, mapa, BSC, KPI, calidad, 5S, SPC, eficacia, variabilidad, flujo, costo y rentabilidad, junto a los conceptos de Lean Six Sigma Green Belt y Business Intelligence.

Los documentos docentes, trabajos grupales y contenido de pago permanecen reservados. Se trata de un prototipo nuevo preparado para revisión: Isabel debe revisar, comprender y aprobar el código y los supuestos antes de presentarlo como muestra de competencias. No se afirma impacto de una operación real, autoría individual de trabajos académicos grupales ni certificación determinada por este proyecto.
