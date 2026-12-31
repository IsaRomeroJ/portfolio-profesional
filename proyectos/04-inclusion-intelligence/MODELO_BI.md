# Modelo Business Intelligence | Inclusion Intelligence

Especificación para reconstrucción en Power BI Desktop. El dashboard entregado es una aplicación HTML autónoma, no un archivo PBIX.

## Relaciones y granularidad

- DimEmployer: id de empresa ficticia, clave única.
- DimMonth: meses 2022-11 a 2026-12, columnas inicio y fin de mes, año, número de mes. Relación 1:* a FactHeadcount y FactInclusionMonth.
- DimYear: 2024 a 2026, relación 1:* a FactAnnualQuota. Para cruces mensuales con base anual, usar las columnas de referencia ya conciliadas de FactInclusionMonth o relacionar por clave empresa-año en una transformación, no crear relaciones ambiguas.
- FactAdjustmentRequest: ID único de solicitud de proceso, empresa, fechas de apertura/objetivo/cierre, categoría y responsable funcional. Sin identidad personal. Relación con DimEmployer. Para flujos de cierre usar una relación inactiva de DimDate con fecha de cierre y USERELATIONSHIP; para stock usar comparaciones de fechas al corte.
- FactInclusionMonth: única fila por empresa-mes; stocks, flujos, numeradores y denominadores.

Todas las relaciones de dimensiones a hechos deben tener filtro unidireccional. No unir hechos directamente. No modelar el escenario como dato observado.

## Power Query

1. Importar los CSV como UTF-8, encabezados de columna. Usar rutas relativas o parámetro `RootFolder`. Los archivos se generan con separador coma.
2. Tipar códigos y meses como texto; año, conteos y días calendario como enteros; `annual_avg` como decimal con locale en-US para punto decimal; fechas ISO de solicitud como date. Las fechas de cierre vacías se conservan como null.
3. Crear DimMonth a partir de meses, `MonthStart = Date.FromText([month] & "-01")`, `MonthEnd = Date.EndOfMonth([MonthStart])`.
4. Revisar cardinalidad, claves únicas, ventana base de 12 meses, y conciliación de fact_annual_quota con fact_headcount. El proyecto incluye SQL independiente para evitar confiar solo en Power Query.
5. Ocultar columnas de agregación de stock y permitir solo medidas de contexto de último corte. Aplicar filtro de empresa antes de acumular brechas.

## DAX ilustrativo

```dax
-- Para KPIs de stock, una fecha de corte explícita.
Corte único = HASONEVALUE(DimMonth[month])
Dotación al corte =
IF([Corte único], SUM(FactInclusionMonth[headcount]), BLANK())
Cuota directa =
IF([Corte único],
   CALCULATE(SUM(FactInclusionMonth[quota]), FactInclusionMonth[obligated] = 1),
   BLANK())
Elegibles directos =
IF([Corte único],
   CALCULATE(SUM(FactInclusionMonth[direct_eligible]), FactInclusionMonth[obligated] = 1),
   BLANK())
Brecha directa =
IF([Corte único],
   SUMX(FILTER(FactInclusionMonth, FactInclusionMonth[obligated] = 1),
        MAX(0, FactInclusionMonth[quota] - FactInclusionMonth[direct_eligible])),
   BLANK())
Brecha escenario 2 =
IF([Corte único],
   SUMX(FILTER(FactInclusionMonth, FactInclusionMonth[obligated] = 1),
        MAX(0, FactInclusionMonth[scenario_quota] - FactInclusionMonth[direct_eligible])),
   BLANK())
Empresas sin brecha =
IF([Corte único],
    COUNTROWS(FILTER(FactInclusionMonth, FactInclusionMonth[obligated] = 1
      && FactInclusionMonth[gap] = 0)), BLANK())
Cierres = SUM(FactInclusionMonth[closed])
Tardíos = SUM(FactInclusionMonth[late])
SLA = DIVIDE([Cierres] - [Tardíos], [Cierres])
P tardíos = DIVIDE([Tardíos], [Cierres])
Días medios = DIVIDE(SUM(FactInclusionMonth[turnaround_days_sum]), [Cierres])
Pendientes =
IF([Corte único], SUM(FactInclusionMonth[backlog]), BLANK())
Vencidos =
IF([Corte único], SUM(FactInclusionMonth[overdue]), BLANK())
Auditoría conforme =
DIVIDE(SUM(FactInclusionMonth[audit_pass]), SUM(FactInclusionMonth[audit_checks]))
Cupos completados =
DIVIDE(SUM(FactInclusionMonth[training_done]), SUM(FactInclusionMonth[training_seats]))
P base 2025 =
CALCULATE([P tardíos], REMOVEFILTERS(DimMonth), DimMonth[year] = 2025)
LCS p =
IF([Corte único] && [Cierres] > 0 && SELECTEDVALUE(DimMonth[year]) >= 2026,
   MIN(1, [P base 2025] + 3*SQRT(DIVIDE([P base 2025]*(1-[P base 2025]), [Cierres]))))
LCI p =
IF([Corte único] && [Cierres] > 0 && SELECTEDVALUE(DimMonth[year]) >= 2026,
   MAX(0, [P base 2025] - 3*SQRT(DIVIDE([P base 2025]*(1-[P base 2025]), [Cierres]))))
```

Power BI: los nombres de tabla se deben ajustar a los nombres de las consultas. Las medidas anteriores son una especificación; no se afirma que se hayan ejecutado en Power BI. En un reporte real revisar alcance de seguridad por empleador, separación de datos de caso, minimización, retención y acceso. El modelo ficticio contiene exclusivamente datos sintéticos.

## Validación

Al corte simulado diciembre 2026, todas las empresas: 5 empresas, 2.198 dotación, 4 obligadas, 18 cuota, 22 elegibles directos en obligadas, brecha 1, 3 empresas sin brecha, 44 cierres, 8 tardíos, 81,82% SLA, 14 pendientes, 1 vencido. Escenario hipotético 2%: brecha 16. Estas cifras se verifican en Python y SQLite.
