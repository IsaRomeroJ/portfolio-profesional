# Especificación de arquitectura BI · PMO Intelligence

**Dashboard de control de cartera**. La aplicación HTML incluida es funcional y autónoma. Este documento describe la arquitectura y sus medidas. Ahora también se incluye la [fuente nativa PBIP/PBIR/TMSL](PMO_PowerBI_Proyecto.zip) con datos embebidos, cuatro páginas, 14 tablas y 44 medidas. **Se incluye también el [PBIX guardado y validado en Power BI Desktop](PMO_Intelligence.pbix).** Ver [instrucciones y criterios de aceptación](POWER_BI.md). El modelo implementado usa un selector independiente y toma el mayor mes seleccionado (por defecto diciembre de 2026), evitando sumar stocks de varios cortes. La especificación DAX histórica de abajo ilustra una alternativa de corte único.

## Modelo semántico

| Tabla Power BI | CSV | Grano |
|---|---|---|
| Dim_Proyecto | dim_project.csv | Proyecto, con programa y responsable funcional |
| Fact_Corte | fact_snapshot.csv | Proyecto-mes, corte acumulado |
| Fact_Flujo | fact_monthly_flow.csv | Proyecto-mes, flujos incrementales |
| Fact_Riesgo | fact_risk.csv | Proyecto-mes-riesgo |
| Fact_Hito | fact_milestone.csv | Proyecto-hito |
| Fact_Prueba | forecast_backtest.csv | Proyecto histórico del holdout |
| Fact_Pronostico | forecast_eac.csv | Proyecto activo elegible, corte fijo |

Relacionar Dim_Proyecto[project_id] (1) a cada hecho (*), filtro único desde dimensión. Dim_Mes[Mes] con 48 primeros días de mes, enero 2023 a diciembre 2026, relación activa a Fact_Corte, Fact_Flujo y Fact_Riesgo. Para hitos usar fecha plan/real como roles separados (o tabla de fechas de hitos) y una medida as-of basada en un selector de corte. Evitar relación muchos-a-muchos entre hechos. Las vistas de forecast usan un corte fijo y deben ignorar el filtro histórico de Dim_Mes; conservar filtro de programa/proyecto. Los valores de prueba no se presentan como historial operativo.

### Tipos

- IDs, nombres, estados y categorías: texto.
- Meses ISO AAAA-MM convertidos a fecha primer día del mes; cierre observado vacío permanece null.
- BAC, PV, EV, AC, EAC, ETC, CV, SV y VAC: CLP entero de 64 bits; formatear visualmente como MM CLP.
- CPI/SPI, ratios de costo y avance: decimal. Probabilidad e impacto: entero ordinal 1–5, no probabilidad porcentual.

## Medidas DAX del corte

```DAX
BAC = IF(HASONEVALUE(Dim_Mes[Mes]), SUM(Fact_Corte[bac_clp]))
PV = IF(HASONEVALUE(Dim_Mes[Mes]), SUM(Fact_Corte[pv_clp]))
EV = IF(HASONEVALUE(Dim_Mes[Mes]), SUM(Fact_Corte[ev_clp]))
AC = IF(HASONEVALUE(Dim_Mes[Mes]), SUM(Fact_Corte[ac_clp]))
CPI = DIVIDE([EV], [AC])
SPI = DIVIDE([EV], [PV])
CV = [EV] - [AC]
SV = [EV] - [PV]
EAC = IF(HASONEVALUE(Dim_Mes[Mes]), SUM(Fact_Corte[eac_clp]))
ETC = [EAC] - [AC]
VAC = [BAC] - [EAC]
Desviación EAC % = DIVIDE([EAC] - [BAC], [BAC])
Avance = DIVIDE([EV], [BAC])
Avance plan = DIVIDE([PV], [BAC])
Proyectos al corte = IF(HASONEVALUE(Dim_Mes[Mes]), DISTINCTCOUNT(Fact_Corte[project_id]))
Riesgos altos = IF(HASONEVALUE(Dim_Mes[Mes]), SUM(Fact_Corte[high_risks]))
Hitos vencidos = IF(HASONEVALUE(Dim_Mes[Mes]), SUM(Fact_Corte[overdue_milestones]))
PV mensual = SUM(Fact_Flujo[pv_month_clp])
EV mensual = SUM(Fact_Flujo[ev_month_clp])
AC mensual = SUM(Fact_Flujo[ac_month_clp])
Riesgos por celda = IF(HASONEVALUE(Dim_Mes[Mes]), COUNTROWS(Fact_Riesgo))
MAE EAC pp = 100 * AVERAGEX(Fact_Prueba, ABS(Fact_Prueba[actual_ratio] - Fact_Prueba[baseline_ratio]))
MAE Ridge pp = 100 * AVERAGEX(Fact_Prueba, ABS(Fact_Prueba[actual_ratio] - Fact_Prueba[ridge_ratio]))
EAC analítico corte fijo = SUM(Fact_Pronostico[modeled_eac_clp])
```

El escenario ajusta la eficiencia futura a elección del usuario (parámetro What-if de −0,15 a +0,15, incrementos 0,05) en el corte diciembre 2026. No modifica hechos. Ejemplo:

```DAX
EAC escenario =
IF(
    HASONEVALUE(Dim_Mes[Mes]),
    SUMX(
        Fact_Corte,
        IF(Fact_Corte[status] = "Cerrado mes", Fact_Corte[ac_clp],
            Fact_Corte[ac_clp] + DIVIDE(
                Fact_Corte[bac_clp] - Fact_Corte[ev_clp],
                Fact_Corte[cpi] * (1 + SELECTEDVALUE(Parametro_CPI[Factor], 0))
            )
        )
    )
)
```

Las medidas de stock deben quedar BLANK sin un corte único. Los flujos mensuales pueden agregarse entre meses. No sumar EAC por meses ni calcular EAC cartera simplemente con BAC/CPI agregado. No usar SPI como porcentaje de días ni confundir EV con ingresos.

## Power Query

Patrón parametrizado para cargar el hecho de corte:

```powerquery
let
  Fuente = Csv.Document(File.Contents(RutaFactCorte),[Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Encabezados = Table.PromoteHeaders(Fuente,[PromoteAllScalars=true]),
  Mes = Table.TransformColumns(Encabezados,{{"month", each Date.FromText(_ & "-01", [Format="yyyy-MM-dd",Culture="en-US"]), type date}}),
  Tipos = Table.TransformColumnTypes(Mes,{{"project_id",type text},{"program",type text},{"bac_clp",Int64.Type},{"pv_clp",Int64.Type},{"ev_clp",Int64.Type},{"ac_clp",Int64.Type},{"eac_clp",Int64.Type},{"cpi",type number},{"spi",type number}}, "en-US")
in Tipos
```

Completar tipos de columnas restantes e importar las otras tablas con parámetros de ruta. Para modelo real incluir controles de calidad, permisos mínimos, gestión de cambios y origen/fecha de actualización. 

## Diseño de páginas

1. Control ejecutivo: segmentadores de programa y proyecto, período único, seis indicadores, serie de flujos, dispersión CPI/SPI, EAC−BAC por programa, matriz de control con formato condicional.
2. Riesgos e hitos: matriz ordinal probabilidad-impacto, conteos y cola de riesgos e hitos; filtro as-of y responsable funcional.
3. Forecast y escenarios: EAC actual, comparación de modelos, error y escenario What-if, tabla de proyectos elegibles con estimación y rango; mantener fecha fija diciembre 2026.

### Pruebas para reconstrucción

- Diciembre 2026: 23 proyectos, BAC 8.671,0 MM CLP, PV 5.223,7 MM, EV 5.008,7 MM, AC 5.667,3 MM, EAC 10.095,9 MM, CPI 0,88 y SPI 0,96.
- Verificar numeradores exactos con `validation.json` y `run_sql.py`. Al filtrar un programa comprobar sumas y recomputar CPI/SPI.
- Validar que hitos observados después del corte no se presentan como cumplidos en meses anteriores.
- Confirmar 10 observaciones en holdout, MAE EAC 2,53 pp frente a Ridge 3,03 pp.
- Parámetro de eficiencia cero ≈ EAC base (diferencias de redondeo) y cambio de signo razonable; no modificar hecho observado.

El caso está preparado para revisión y aprendizaje, no para operar una cartera real sin validación de negocio, fuentes autorizadas y gobierno.
