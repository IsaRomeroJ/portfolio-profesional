# PMO avanzado · Planificación, EDT y control de proyectos

**Caso demostrativo industrial de Isabel Romero — caso de estudio ficticio.** Se amplía el proyecto de control EVM con un submodelo de planificación reproducible. Todos los proyectos, cronogramas, costos, retrasos, cambios y registros RAID son ficticios. No se afirma experiencia profesional en dirección de proyectos.

## Explorar

- [Tablero de planificación interactivo](planificacion.html) — Gantt base vs pronóstico, ruta crítica, holgura, avance de actividades, matriz de cartera, curva S, cambios y RAID.
- [Power BI Desktop (.pbix)](PMO_Intelligence.pbix) · [Proyecto nativo Power BI (fuentes descargables)](PMO_PowerBI_Proyecto.zip) · [Pruebas nativas](POWER_BI.md) — modelo validado en Desktop, datos integrados.
- [Código Python](planificacion.py) · [Validación Python + SQLite](planning_validation.json) · [Construcción nativa Power BI](build_powerbi.py).

## 1. Planeación de alcance y línea base

Se amplían los 96 proyectos existentes con 768 actividades de ocho elementos de la EDT por proyecto, en seis paquetes: inicio, diseño, adquisiciones, ejecución, validación y cierre. Las actividades son homogéneas para comparar escenarios, no un presupuesto contractual ni una EDT diseñada para una obra concreta.

| EDT | Actividad | Predecesora(s) |
|---|---|---|
| 1.1 | Inicio y definición | — |
| 2.1 | Ingeniería de detalle | 1.1 |
| 2.2 | Permisos y aseguramiento | 1.1 |
| 3.1 | Compras y contratación | 2.1, 2.2 |
| 3.2 | Fabricación / suministro | 3.1 |
| 4.1 | Ejecución e instalación | 3.2 |
| 5.1 | Pruebas y puesta en marcha | 4.1 |
| 6.1 | Entrega y cierre | 5.1 |

Los 768 vínculos son fin–inicio (FS), desfase cero, en días calendario. La fecha inicial y final de línea base coincide con el primer día del mes inicial y último día del mes de término de cada proyecto original. Se asignan duraciones enteras y se ajusta ejecución para conciliar la ruta crítica con la duración base. No se simulan calendarios laborales ni recursos limitados.

## 2. Método de ruta crítica (CPM)

Recorrido hacia adelante: ES = máximo EF de predecesores; EF = ES + duración. Recorrido hacia atrás: LF = mínimo LS de sucesores; LS = LF − duración. Holgura total = LS − ES. Actividades de holgura cero son críticas en la **línea base**. Se emplean intervalos exclusivos internamente y fechas de fin inclusivas para visualización. La ruta crítica puede cambiar en ejecución; el dashboard no pretende identificar la ruta crítica dinámica de una obra real.

## 3. Seguimiento y previsión

Corte fijo: 31-12-2026. Los proyectos cuyo cierre está observado se simulan cerrados a fin de su mes de término; los abiertos tienen un escenario de pronóstico que utiliza SPI del último corte, acotado para evitar valores inverosímiles. Se escalan duraciones manteniendo el orden FS. Las fechas de actividad son inventadas y únicamente se consideran observadas si son anteriores o iguales al corte. El pronóstico no constituye ML de fechas ni garantía de cumplimiento.

La desviación de plazo se expresa como fecha prevista menos fecha base, en días calendario. Actividad vencida abierta: fin base anterior al corte, sin fecha de cierre observada en el submodelo. Avance de tarea estimado por tiempo transcurrido de su escenario; **no es avance físico medido ni equivale a EV/BAC**. El modelo original EVM conserva sus valores y metodología (PV, EV, AC, CPI, SPI y EAC), y las curvas S usan los flujos originales. No se suman acumulados de múltiples meses.

## 4. Gestión de control y decisiones

- Gantt con fechas base y escenario, holgura cero, predecesoras y estado.
- Matriz de cartera: plazo, tareas cerradas, críticas y abiertas vencidas.
- Curva S: PV/EV/AC acumulados por proyecto; las diferencias monetarias requieren análisis de causa.
- 23 solicitudes de cambio sintéticas: exposición de plazo y costo; no se presentan como decisiones aprobadas. BAC y línea base permanecen intactos.
- 16 elementos RAID abiertos sintéticos, con prioridad, rol funcional, acción y vencimiento. No implica autoridad de la autora sobre un equipo.
- Ciclo de control recomendado: registrar corte → validar datos → revisar desviaciones → estimar impacto → proponer acción → evaluar cambio → aprobar por autoridad competente → actualizar línea base solo si procede → comprobar efectividad.

## 5. Archivos reproducibles

| Tabla | Grano / función |
|---|---|
| [fact_schedule.csv](fact_schedule.csv) | Una actividad por proyecto: EDT, fechas, dependencias, duración, CPM, estado y avance |
| [fact_dependency.csv](fact_dependency.csv) | Una dependencia FS por par de actividades |
| [fact_project_plan.csv](fact_project_plan.csv) | Un resumen por proyecto en el corte fijo |
| [fact_change.csv](fact_change.csv) | Una solicitud por proyecto presente en diciembre de 2026 |
| [fact_raid.csv](fact_raid.csv) | Un ítem de control abierto por proyecto elegible |

Reproducción: ejecutar primero `python pmo_analytics.py`, luego `python planificacion.py` y `python build_powerbi.py`. El script de planificación verifica unicidad, 96 proyectos, ocho actividades por proyecto, relación FS (base y pronóstico) mediante SQLite, holguras, fin de línea base/estimado y ausencia de fechas de cierre futuras.

## 6. Defensa técnica del caso

1. Seleccionar un proyecto abierto y explicar qué indica CPI (<1 gasto mayor que valor ganado) frente a SPI (<1 valor ganado menor a valor planificado).
2. En la vista Gantt explicar qué actividades carecen de holgura y por qué una ruta crítica no se obtiene simplemente del SPI.
3. Contrastar estado de fechas y curva S; distinguir desvío de costo del desvío calendario.
4. Revisar un registro de cambio, explicar por qué la exposición no significa presupuesto aprobado y qué información adicional requeriría (recursos, restricciones, costos comprometidos).
5. Mostrar el esquema dimensional y una medida DAX; ejecutar verificaciones Python/SQLite. Defender límites del modelo sintético: metodología, no resultados ejecutados ni generalización real.

Referencias técnicas de formato de Power BI: [proyectos PBIP](https://learn.microsoft.com/power-bi/developer/projects/projects-overview), [PBIR](https://learn.microsoft.com/power-bi/developer/projects/projects-report) y [modelo semántico](https://learn.microsoft.com/power-bi/developer/projects/projects-dataset).
