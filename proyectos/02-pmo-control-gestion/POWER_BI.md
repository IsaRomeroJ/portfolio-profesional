# PMO Intelligence | Power BI Desktop nativo

**Implementación validada en Power BI Desktop el 31-12-2026.** Caso de demostración con datos completamente sintéticos, sin resultados laborales atribuidos.

## Archivos

- [PMO_Intelligence.pbix](PMO_Intelligence.pbix): archivo nativo editable, guardado en Power BI Desktop con datos cargados y tema ejecutivo aplicado. Descargar y abrir en Desktop.
- [PMO_PowerBI_Proyecto.zip](PMO_PowerBI_Proyecto.zip): fuente del proyecto PBIP/PBIR/TMSL, consultas Power Query, tablas, relaciones, medidas, visuales y tema; extraer toda la carpeta antes de abrir PMO Intelligence.pbip. No contiene cachés locales, credenciales ni rutas específicas del equipo. En caso de que abra sin datos, actualizar manualmente y guardar.
- [powerbi_validation.json](powerbi_validation.json): verificación observada en Desktop.
- [build_powerbi.py](build_powerbi.py): genera la base PBIP reproducible desde los CSV; después de regenerar, abrir en Desktop, actualizar e importar el tema incluido.
- [Dashboard de planificación web](planificacion.html): Gantt, ruta crítica, curva S, matriz y cambios. El Gantt gráfico está en la aplicación web; el informe PBIX contiene la EDT, fechas, holguras, matriz de planificación y curva S.

## Contenido del modelo
14 tablas, 14 relaciones, 44 medidas DAX y cuatro páginas nativas con 43 visualizaciones.

1. **Control ejecutivo EVM:** cartera, BAC, AC, CPI, SPI, EAC, curvas S, comparación de desviación por programa y matriz de cartera.
2. **Planificación CPM:** EDT, actividades, predecesoras, fechas, holguras, atrasos y avance al corte fijo 31-12-2026.
3. **Riesgos, hitos y cambios:** riesgos al corte, solicitudes no aprobadas y elementos RAID abiertos; registro histórico de riesgos.
4. **Forecast:** comparación de modelos sobre la prueba temporal, costo final previsto e intervalos empíricos de residuos. Se conserva el método EVM como benchmark de menor MAE.

Power Query importa fuentes embebidas y tipos explícitos; el modelo dimensional tiene filtros uno-a-muchos. Los segmentos de programa, proyecto y corte permiten seleccionar el alcance. El selector del corte es independiente; ante selección múltiple se utiliza el último mes. Planificación, cambios, RAID y forecast permanecen fijos a diciembre de 2026.

## Verificación nativa

| Referencia validada | Resultado observado |
|---|---:|
| Proyectos al corte | 23 |
| BAC | 8.671,0 MM CLP |
| AC | 5.667,3 MM CLP |
| CPI / SPI | 0,88 / 0,96 |
| EAC | 10.095,9 MM CLP |
| Cartera de planificación / actividades | 96 / 768 |
| Tareas cerradas / críticas abiertas / vencidas abiertas | 685 / 79 / 9 |
| Riesgos altos / hitos vencidos | 9 / 4 |
| MAE EVM / Ridge | 2,53 / 3,03 pp |

Se abrió el PBIP, se cargaron las tablas con Power Query, se inspeccionaron las cuatro páginas, se aplicó el tema y se guardó el PBIX desde la aplicación. No se afirma prueba exhaustiva de todas las medidas o combinaciones de filtros. No se ha publicado a Power BI Service y no se necesita cuenta para abrir el PBIX en Desktop.
