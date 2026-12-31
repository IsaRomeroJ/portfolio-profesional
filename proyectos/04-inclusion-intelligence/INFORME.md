# Informe técnico | Inclusion Intelligence
**Gestión de inclusión laboral, Lean Six Sigma y control de gestión industrial**  
Isabel Antonia Romero Juica · Caso demostrativo, versión 1.0 · diciembre 2026

## Resumen ejecutivo

Una organización industrial debe contar con un sistema de gestión de inclusión laboral que sea auditable, oportuno y orientado a eliminar barreras, no solamente a alcanzar una cifra de contratación. Este caso modela cinco empleadores ficticios independientes con 36 meses de información. Se diseña un sistema de control que combina referencias de contratación directa, accesibilidad, capacitación, solicitudes de ajuste y gobernanza.

El diagnóstico del corte simulado diciembre 2026 obtiene 2.198 personas de dotación; cuatro de cinco empleadores superan el umbral anual. Los cuatro suman una referencia de 18 contratos y 22 personas elegibles directamente contratadas, pero una empresa tiene una brecha de una persona. El control debe realizarse por empresa: un excedente de una no compensa a otra. Con una cuota hipotética del 2%, la brecha sumada subiría a 16 personas. No constituye una conclusión de cumplimiento.

Un segundo frente estudia la oportunidad de gestión de solicitudes de ajustes. Los resultados generados muestran 53,6% de cierres dentro de un SLA interno de 10 días calendario en 2025 y 80,0% en 2026, con una reducción del tiempo promedio de 11,84 a 7,88 días. La mejora está incorporada intencionalmente en la generación sintética, no demuestra efecto causal o logro laboral.

## 1. Acta del proyecto (Define)

| Campo | Definición simulada |
|---|---|
| Problema | Control fragmentado de cuota, trazabilidad de solicitudes de ajuste, accesibilidad y evidencia anual. |
| Propósito | Centralizar la visibilidad de brechas, mejorar oportunidad de respuesta y continuidad del seguimiento con un proceso inclusivo. |
| Alcance | Cinco empleadores ficticios; períodos enero 2024 a diciembre 2026; referencia histórica de dotación desde noviembre 2022. |
| Cliente del proceso | Personas solicitantes, jefaturas, gestión de personas, gestoría de inclusión y responsables de accesibilidad. |
| Patrocinio | Dirección de personas; cada empleador conserva su propia responsabilidad. |
| Objetivos internos | SLA ≥85% de solicitudes cerradas en 10 días calendario; auditoría de accesibilidad ≥85% de checks; capacitación ≥90% de cupos planificados; revisión mensual sin brechas directas no gestionadas. |
| Restricciones | No utilizar datos de personas, diagnósticos, RUT, pensiones, empleadores reales ni decisiones de selección individuales. No prometer cumplimiento. |
| Entregables | Diagnóstico, carta p, Pareto, matriz de acciones, modelo BI y sistema de seguimiento. |

### CTQ (Critical to Quality)

| Necesidad | CTQ | Métrica |
|---|---|---|
| Respuesta respetuosa y predecible | Oportunidad del proceso | Cierres en SLA / cierres |
| Acceso efectivo | Control de barreras | Checks conformes / checks auditados |
| Competencia organizacional | Capacitación planificada | Cupos completados / cupos programados |
| Trazabilidad interna | Ajustes pendientes con responsable | Stock pendiente y vencido a una fecha de corte |
| Gobernanza de inclusión | Identificación de brecha | Máx(referencia anual − contratación directa elegible, 0), por empleador |

El SLA es un estándar operativo definido para el ejercicio. No es un plazo legal, una autorización de ajuste ni una justificación de rechazo. La urgencia y el diálogo con cada persona requieren tratamiento adecuado más allá del tablero.

### SIPOC

| Proveedores | Entradas | Proceso | Salidas | Clientes |
|---|---|---|---|---|
| RRHH, solicitantes, TI, infraestructura y compras | Solicitud accesible, contexto del puesto, necesidad funcional, evidencia autorizada | Recibir → registrar → acordar responsable → evaluar alternativas con la persona → ejecutar → confirmar eficacia → cerrar | Registro de gestión, acuerdos, evidencias de ejecución y acciones de seguimiento | Persona solicitante, gestoría de inclusión, responsables funcionales y dirección |

## 2. Marco de referencia chileno

Corte normativo consultado: **30-12-2026**. Las reglas siguientes son una modelación pedagógica de contratación directa, no asesoría legal.

- Para la comunicación electrónica anual, la Dirección del Trabajo indica considerar 12 meses anteriores al 31 de octubre del año previo. La referencia del 1% se determina sobre ese promedio; si el cálculo tiene decimales, se aproxima al entero inferior. La obligación se verifica por empleador y durante cada mes de la anualidad, no recalculando sobre la dotación mensual. Véanse las referencias [1], [2], [3].
- Se simula una base completa de 12 meses por empresa, no empresas recién iniciadas. Si la media es menor a 100 se marca fuera del umbral; no se infiere que quede exenta de otras obligaciones de no discriminación o accesibilidad.
- La Ley 21.275 y el art. 157 quáter incorporan exigencias de gestión, competencias acreditadas y políticas/capacitación. El tablero incluye dos banderas internas (gestor y política), sin interpretar que su valor positivo pruebe cumplimiento. Véanse [4] y [5].
- La Ley 21.690 modifica el marco y prevé aumento condicionado de cuota a 2% ([6], [7]). La ficha pública de la DT actualizada el 17-12-2026 confirma 1% al corte de este caso. El 2% se muestra como un escenario hipotético, no una exigencia vigente.
- No se simulan medidas subsidiarias, causal fundada, registro de contratos, vigencia documental, declaración electrónica real o fiscalización. La elegibilidad directa es una cantidad ficticia asumida; no se determina a partir de datos sensibles. Una brecha de contratación directa no es un dictamen de incumplimiento.

### Referencias oficiales (consultadas el 30-12-2026)

1. Dirección del Trabajo, [Cálculo del 1% y redondeo](https://www.dt.gob.cl/portal/1628/w3-article-116520.html).
2. Dirección del Trabajo, [ORD. N°503, 27-10-2026](https://dt.gob.cl/legislacion/1624/w3-article-129889.html).
3. Dirección del Trabajo, [Comunicación electrónica anual, actualización 17-12-2026](https://dt.gob.cl/portal/1626/w3-article-118013.html).
4. Dirección del Trabajo, [ORD. N°1513/42](https://www.dt.gob.cl/legislacion/1624/w3-article-125364.html).
5. Dirección del Trabajo, [ORD. N°1317, capacitación anual](https://www.dt.gob.cl/legislacion/1624/w3-article-125128.html).
6. Biblioteca del Congreso Nacional, [Ley 21.690, disposición transitoria](https://www.bcn.cl/leychile/navegar?idNorma=1206100).
7. Dirección del Trabajo, [ORD. N°693/26, Ley 21.690](https://www.dt.gob.cl/legislacion/1624/w3-article-126809.html).

El ejercicio integra diagnóstico, planificación, capacitación, indicadores y mejora continua mediante un caso y datos sintéticos generados para el estudio.

## 3. Medición y gobierno de datos (Measure)

### Fuentes sintéticas

| Tabla | Cantidad | Uso |
|---|---:|---|
| Maestro empresas | 5 | Filtro y entidad responsable |
| Dotación histórica | 250 | 50 meses por empresa; base anual y dotación mensual |
| Base de referencia anual | 15 | 3 años × 5 empresas |
| Solicitudes de ajuste | 1.601 | Eventos ficticios con ID de solicitud, fechas y categoría; no personas |
| Control mensual | 180 | 36 meses × 5 empresas |

Todos los registros se crean reproduciblemente mediante semilla 20261230. La estructura evita datos sensibles. Las categorías se refieren a procesos de gestión, no a discapacidades. El cierre no necesariamente acredita satisfacción o eficacia: si se implementa en una organización se requiere validación cualitativa y mecanismos de retroalimentación accesibles.

### Diccionario KPI

| KPI | Cálculo y alcance |
|---|---|
| Promedio base anual | Suma dotación mensual de noviembre del año -2 a octubre del año -1 / 12 |
| Referencia directa 1% | Parte entera inferior de promedio × 0,01 cuando promedio ≥100 |
| Referencia hipotética 2% | Parte entera inferior de promedio × 0,02 bajo el mismo supuesto de umbral |
| Brecha directa | Máximo (referencia − directos elegibles, cero). Sumar por empresa, no usar diferencia global |
| Empresas sin brecha | Conteo de empresas obligadas cuya brecha directa es cero |
| SLA | Cierres de solicitudes dentro de 10 días calendario / cierres del período |
| Carta p | Cierres fuera del SLA / cierres del mes. Denominador cambia por período |
| Tiempo medio | Suma días de solicitudes cerradas / número de cierres |
| Backlog | Solicitudes abiertas a la fecha de corte que no se han cerrado |
| Vencidas | Backlog cuya fecha objetivo es anterior al corte; no contar una solicitud con fecha objetivo igual al corte |
| Auditoría de accesibilidad | Checks conformes / checks auditados, no sitios ni personas únicas |
| Cupos capacitación | Cupos completados / cupos programados del período, no cobertura de personas únicas |

No sumar dotaciones, cuotas, brechas, pendientes o vencidos a través de meses como si fueran personas distintas. Los flujos de solicitudes y denominadores de checks/cupos sí pueden agregarse por período. Los promedios se ponderan por denominador; no promediar porcentajes o medianas de áreas.

### Plan de medición

Para una aplicación real: dueño de dato por empresa, calendario de corte, trazabilidad de origen, reconciliación con registros autorizados, control de doble conteo de personas elegibles, revisión independiente de criterios legales y documentación de cambios de definición. Las solicitudes se registran con mínima información necesaria y con accesos limitados. Solo datos agregados se incluyen en el dashboard ejecutivo. Los registros de proceso individuales reales requieren controles de privacidad adecuados.

## 4. Análisis (Analyze)

### Comparación operacional

| Métrica ponderada | 2025 (base) | 2026 (simulación piloto) | Cambio |
|---|---:|---:|---:|
| Cierres | 528 | 534 | +6 |
| Cierres tardíos | 245 | 107 | −138 |
| Cierres dentro de SLA | 53,60% | 79,96% | +26,36 pp |
| Días promedio | 11,84 | 7,88 | −3,97 días |
| Auditoría de accesibilidad | 67,66% | 86,95% | +19,29 pp |
| Cupos completados | 69,86% | 91,91% | +22,05 pp |

El resultado es descriptivo. El generador asignó explícitamente duraciones más bajas y mayores probabilidades de conformidad desde enero 2026. No hay grupo de control, aleatorización real ni medición de impacto causal. La meta de 85% SLA no se alcanza en el agregado de 2026 pese a la mejora simulada, por lo que se mantiene como foco de gestión.

### Pareto: cierres tardíos 2025 vs 2026

| Categoría registrada | 2025 | 2026 |
|---|---:|---:|
| Proveedores y compras | 59 | 32 |
| Coordinación y responsables | 59 | 16 |
| Información/documentación | 58 | 18 |
| Accesibilidad física | 39 | 21 |
| Accesibilidad digital | 30 | 20 |
| Total | 245 | 107 |

En 2025 las tres primeras acumulan 176/245 (71,8%). En 2026 proveedores y compras continúa como mayor categoría (32/107); se prioriza investigación sin atribuir causalidad a la etiqueta.

### Carta p

Unidad de defecto: cierre fuera del SLA interno. Una solicitud cerrada constituye una oportunidad. Se toma la media ponderada base 2025 p̄ = 245/528 = 0,4640. Para cada mes de 2026, con número de cierres n:

- Límite de control superior = mín(1, p̄ + 3 × sqrt(p̄(1−p̄)/n)).
- Límite inferior = máx(0, p̄ − 3 × sqrt(p̄(1−p̄)/n)).

Un punto fuera de límites es señal para investigar; no significa incumplimiento legal ni prueba de estabilidad. Se usa la misma base según filtro de empresa, no se utilizan datos posteriores al corte. El gráfico no evalúa dependencia de procesos, sobredispersión, reglas de rachas o capacidad del proceso. Una implementación real exige evaluar supuestos e independencia de datos.

### Ishikawa: hipótesis a verificar

| Familia | Hipótesis | Evidencia a levantar |
|---|---|---|
| Método | Ingreso no estandarizado y traspasos poco claros | Mapa de tiempos entre etapas, revisión de solicitudes |
| Personas | Roles y responsables no definidos | Entrevistas, matriz RACI, historial de escalamiento |
| Tecnología | Canal digital inaccesible o formulario difícil | Pruebas accesibles con participación voluntaria |
| Materiales | Dependencia de proveedor y adquisición | Tiempos de cotización, compra e instalación |
| Entorno | Barreras físicas no identificadas a tiempo | Checklist participativo y evidencia técnica |
| Medición | Fechas inconsistentes o cierre sin confirmación | Auditoría documental con doble revisión |

## 5. Intervención propuesta (Improve)

El caso no prescribe decisiones sobre personas. Propone mejorar procesos de forma participativa y accesible.

| Acción | Prioridad | Entregable | Indicador de control |
|---|---|---|---|
| Canal accesible de solicitudes y registro mínimo | Alta | Formulario accesible, canal alternativo y registro de proceso | Tiempo hasta asignación y porcentaje de cierres en SLA |
| Responsables y triage | Alta | RACI, protocolo de derivación y revisión de urgencia | Pendientes vencidos |
| Coordinación compras e infraestructura | Alta | Catálogo de alternativas, revisión técnica y acuerdos de nivel de servicio | Demoras de categoría proveedores |
| Revisión participativa de accesibilidad | Alta | Checklist y mecanismo de reporte de barreras | Checks conformes y verificación de cierre |
| Capacitación por roles | Media | Plan anual y registro de cupos | Cupos completados, evaluación cualitativa |
| Seguimiento de cuota por empleador | Alta | Conciliación, vacantes accesibles y revisión de documentación autorizada | Brecha directa por entidad, no por individuo |

### Piloto y despliegue

Semana 1: acordar CTQ, actores, privacidad y línea base. Semanas 2–3: mapear proceso y validar barreras. Semanas 4–5: prueba de canal accesible, asignación de responsable y seguimiento. Semanas 6–8: evaluar tiempos, calidad y retroalimentación; ajustar controles antes de escalar. Plan hipotético; no se representa como ejecución.

### RACI funcional

| Actividad | Dirección personas | Gestoría inclusión | RRHH | TI / Infraestructura | Compras |
|---|---|---|---|---|---|
| Aprobar plan y metas | A | R | C | C | C |
| Diagnóstico, política, evidencia | A | R | C | C | I |
| Registro y seguimiento | I | A | R | C | C |
| Ajustes técnicos | I | C | C | A/R | R |
| Capacitación | A | R | R | C | I |
| Revisión mensual | A | R | C | C | C |

A = accountable (responsable final), R = responsable de ejecución, C = consultado, I = informado. La persona solicitante participa en evaluación y confirmación mediante canales adecuados, sin exponer información personal en el tablero.

## 6. Control y escalamiento (Control)

| Control | Frecuencia | Excepción | Respuesta |
|---|---|---|---|
| Referencia anual | Enero + revisión normativa | Base incompleta o cambio legal | Revisar con asesoría competente, no inferir cuota |
| Brecha directa | Mensual | Mayor a cero en cualquier entidad | Plan de acción, revisión inclusiva y documentación |
| Solicitudes vencidas | Semanal | Pendiente posterior a fecha objetivo | Escalamiento, contacto accesible y seguimiento |
| SLA | Mensual | Bajo 85% o señal carta p | Revisar causas y responsables |
| Accessibilidad | Mensual | Menos de 85% checks | Priorizar barreras, asignación y verificación |
| Capacitación | Mensual | Menos de 90% cupos | Reprogramar refuerzo y verificar aprendizaje |
| Evidencia de gestor y política | Mensual | Registro interno pendiente | Revisar evidencia autorizada y vigencia |
| Revisión de privacidad | Trimestral | Exposición innecesaria | Restringir, eliminar duplicaciones y auditar acceso |

### Ejemplo de decisión al corte

E04 (Infraestructura D) muestra base anual 222,33 personas, cuota de referencia 2 y directos elegibles 1. Aunque el grupo total tiene 22 sobre 18, se mantiene brecha directa de 1. Además muestra una solicitud pendiente vencida; se ponen ambas excepciones en cola de gestión. Revisar oportunidad y barreras de contratación sin decidir sobre candidatos individuales.

## 7. Modelo de datos, controles y reproducibilidad

El dashboard se construye como HTML autónomo con filtros empresa y mes, tres vistas, exportación CSV y escenario de 2%. El modelo dimensional y las medidas de Power BI se documentan en [MODELO_BI.md]. No se incluye PBIX ejecutado.

Python genera los datos y recalcula agregados; SQLite reconstruye las ventanas anuales, cierres, stock, vencimiento y brechas desde hechos; verifica 15 bases y 180 cortes. El archivo [sql_validation.json](sql_validation.json) documenta los resultados. Los dashboards no se conectan a registros de empleadores reales.

## 8. Limitaciones, próximos pasos y ética del dato

Simulación de alcance demostrativo, no auditoría legal, resultados reales ni garantía de impacto. No existe modelación de trabajadores individuales, causas protegidas, remuneración, prestaciones, salud o decisiones de empleo. No hay evaluación de la eficacia percibida del ajuste, equidad de selección o permanencia individual; una organización real deberá definir estas métricas con garantías de privacidad y participación informada. Validar normativa, fuentes y responsables antes de toda aplicación real. La inclusión efectiva exige más que cuota o indicadores: participación, accesibilidad, dignidad y no discriminación.
