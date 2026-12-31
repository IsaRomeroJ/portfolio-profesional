# Modelo dimensional y medidas de Power BI

La app HTML ya funciona sin Power BI. Este documento especifica la versión nativa que puede reconstruirse con Power BI Desktop; **no implica que exista un archivo PBIX ejecutado**.

## Importación y relaciones

1. Importar los cinco CSV UTF-8 con Power Query. Fijar cultura en-US para decimales y fechas ISO; convertir vacantes con cierre vacío a null. IDs como texto; cantidades y pesos CLP enteros; promedios y forecast decimales. `month` debe convertirse en fecha (primer día del mes).
2. `Dim_Contrato` (dim_contract.csv) uno-a-muchos a los hechos por contract. Filtro unidireccional. No unir hechos entre sí.
3. Crear `Dim_Mes` con una fila por primer día de mes entre enero 2024 y enero 2027. Relacionarla uno-a-muchos con Fact_Workforce, Fact_Backtest y Fact_Pronostico por mes. Para fechas de vacantes, usar Dim_Fecha diaria con relación activa a open_date, inactiva a close_date y medida USERELATIONSHIP; no combinar filtros simultáneos de fechas sin definir explícitamente el corte.
4. Fact_Workforce es snapshot mensual. Las medidas de stock deben fijar un único corte; los KPI del tablero se calculan para el mes único seleccionado. Fact_Pronostico utiliza corte fijo del último dataset, no se filtra con períodos históricos. Fact_Backtest conserva los meses de prueba.

## Medidas DAX (renombrar tablas tras importación)

```DAX
Dotación cierre = IF(HASONEVALUE(Dim_Mes[Mes]), SUM(Fact_Workforce[hc_close]))
Dotación plan = IF(HASONEVALUE(Dim_Mes[Mes]), SUM(Fact_Workforce[hc_plan]))
Brecha = [Dotación cierre] - [Dotación plan]
Cobertura = DIVIDE([Dotación cierre], [Dotación plan])
Altas = SUM(Fact_Workforce[hires])
Bajas = SUM(Fact_Workforce[exits])
Rotación mensual = IF(HASONEVALUE(Dim_Mes[Mes]), DIVIDE([Bajas], SUM(Fact_Workforce[hc_avg])))
Ausentismo = DIVIDE(SUM(Fact_Workforce[absence_hours]), SUM(Fact_Workforce[scheduled_hours]))
Horas extra = SUM(Fact_Workforce[overtime_hours])
Costo personal CLP = SUM(Fact_Workforce[cost_clp])
Presupuesto CLP = SUM(Fact_Workforce[budget_clp])
Desviación costo % = DIVIDE([Costo personal CLP]-[Presupuesto CLP], [Presupuesto CLP])
Solicitudes = SUM(Fact_Workforce[requests])
Cierres = SUM(Fact_Workforce[filled])
Cierres SLA = SUM(Fact_Workforce[within_sla])
SLA % = DIVIDE([Cierres SLA], [Cierres])
Días medio cierre = DIVIDE(SUM(Fact_Workforce[sum_days]), [Cierres])
Backlog corte = IF(HASONEVALUE(Dim_Mes[Mes]), SUM(Fact_Workforce[backlog]))
Backlog vencido = IF(HASONEVALUE(Dim_Mes[Mes]), SUM(Fact_Workforce[overdue]))
Acreditación = IF(HASONEVALUE(Dim_Mes[Mes]), DIVIDE(SUM(Fact_Workforce[accredited]),[Dotación cierre]))
MAE Ridge = AVERAGEX(Fact_Backtest, ABS(Fact_Backtest[actual]-Fact_Backtest[ridge]))
MAE Base = AVERAGEX(Fact_Backtest, ABS(Fact_Backtest[actual]-Fact_Backtest[naive]))
WAPE Ridge = DIVIDE(SUMX(Fact_Backtest, ABS(Fact_Backtest[actual]-Fact_Backtest[ridge])), SUM(Fact_Backtest[actual]))
Demanda estimada = SUM(Fact_Pronostico[estimate])
```

Para una tendencia, cada marca del eje Mes aporta su propio contexto de filtro. No sumes un total anual de dotación ni backlog. Rotación anual requiere otra fórmula y población; no sumar porcentajes mensuales. En la página de validación mostrar MAE por contrato-mes y no MAE de la suma agregada de cartera.

## Power Query: patrón de transformación

```powerquery
let
  Fuente = Csv.Document(File.Contents(RutaFactWorkforce),[Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Encabezados = Table.PromoteHeaders(Fuente,[PromoteAllScalars=true]),
  Mes = Table.TransformColumns(Encabezados,{{"month", each Date.FromText(_ & "-01", [Format="yyyy-MM-dd",Culture="en-US"]), type date}}),
  Tipos = Table.TransformColumnTypes(Mes,{{"contract",type text},{"hc_close",Int64.Type},{"hc_plan",Int64.Type},{"hc_avg",type number},{"cost_clp",Int64.Type},{"budget_clp",Int64.Type}}, "en-US")
in Tipos
```

Completar las demás columnas con tipos según diccionario. Parametrizar RutaFactWorkforce y las restantes rutas de CSV. Antes de conectar fuentes reales aplicar permisos, privacidad y reconciliación.

## Diseño de informe

- Vista 1: seis KPI prioritarios, tendencia dotación/plan, costo/presupuesto por contrato, alertas y matriz de control con formato condicional.
- Vista 2: solicitud/cierre por mes, backlog por etapa al corte, SLA, acreditación y matriz de seguimiento.
- Vista 3: comparación temporal de real sintético, modelo Ridge y baseline; MAE/RMSE/WAPE; previsión enero 2027 con rangos orientativos.

Validaciones sugeridas en Power BI: diciembre 2026 debe mostrar 802/842 de cobertura, 23/37 de SLA, 56/811,5 de rotación, 25 backlog, 1 vencida; cambiar a un contrato y comprobar sus numeradores contra CSV. Comparar MAE y WAPE con validation.json. Pruebas de actualización e interacciones quedan pendientes para un PBIX real.
