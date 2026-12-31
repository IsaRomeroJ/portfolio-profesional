# Modelo BI · Inteligencia de calidad Six Sigma

**Complemento del caso DMAIC del laboratorio minero — caso de estudio ficticio.**
El dashboard web autónomo funciona sin Power BI ni Excel. El siguiente modelo permite reconstruirlo como informe nativo de Power BI Desktop, pero no constituye un archivo PBIX ejecutado ni certificado.

## Objetivo, contexto y grano

Medir capacidad y estabilidad del CTQ hipotético «porcentaje de material pasante del tamiz de 75 µm», con especificación propuesta 80–90% y objetivo 85%. El conjunto es independiente del dataset de tiempo de ciclo del caso principal. Todos los valores y cambios se generan artificialmente; una operación real debe determinar sus propias especificaciones, plan de medición y muestreo.

| Tabla | Archivo | Grano |
|---|---|---|
| Fact_CTQ | observaciones_ctq.csv | Fase × subgrupo × lectura |
| Fact_MSA | mediciones_msa.csv | Pieza × operador × repetición |
| KPI_Fase | indicadores_fase.csv | Una fila por fase |
| Dim_Fase | Calculada | Base → Piloto → Seguimiento |

Relaciones: Dim_Fase[fase] 1→* Fact_CTQ[fase] y Dim_Fase[fase] 1→1 KPI_Fase[phase], filtro unidireccional desde dimensión. Fact_MSA es un estudio independiente, no filtrable por fase. Hacer la conversión de tipos de datos usando cultura en-US para los decimales de los CSV; confirmar que n=375 en Fact_CTQ y n=90 en Fact_MSA.

## Medidas DAX propuestas

```DAX
Dim_Fase =
DATATABLE("fase", STRING, "orden", INTEGER,
    {{"Base", 1}, {"Piloto", 2}, {"Seguimiento", 3}})

Lecturas = COUNTROWS(Fact_CTQ)
Defectos = SUM(Fact_CTQ[fuera_especificacion])
Conformidad = 1 - DIVIDE([Defectos], [Lecturas])
DPMO observado = DIVIDE([Defectos], [Lecturas]) * 1000000
Media CTQ = AVERAGE(Fact_CTQ[pasante_pct])
Cpk fase = SELECTEDVALUE(KPI_Fase[cpk])
Cp fase = SELECTEDVALUE(KPI_Fase[cp])
Ppk fase = SELECTEDVALUE(KPI_Fase[ppk])
Pp fase = SELECTEDVALUE(KPI_Fase[pp])
Señales fase = SELECTEDVALUE(KPI_Fase[flags_total])
Subgrupos fase = SELECTEDVALUE(KPI_Fase[subgroups])
Cpk objetivo = 1.33
Brecha Cpk = [Cpk fase] - [Cpk objetivo]
```

Estas medidas utilizan agregados calculados en Python para índices de capacidad calculados a nivel fase, no un promedio de Cpk. En una visual que mezcle fases los índices retornan BLANK; usar el segmentador de una sola fase o una matriz por fase. No utilizar el «gran total» de señales como suma sin recalcular al grano correcto.

Para reconstruir X̄ y R, importar Fact_CTQ, agrupar por fase/subgrupo y calcular media, rango y n. Las constantes A2=0,577, D3=0, D4=2,114, d2=2,326 aplican al tamaño fijo n=5. Calcular límites a partir de Base o Piloto según corresponda; para Seguimiento congelarlos en Piloto. El JSON de resultados conserva todas las medias, rangos, límites y componentes MSA. Evitar un promedio de desviaciones estándar; no confundir límites de control con especificación.

## Diseño recomendado

Página principal compacta de 16:9 con cinco KPI, histograma y gráfico X̄ en dos visuales anchos, gráfico R, componentes de varianza MSA y matriz comparativa por fase. Una única selección de fase gobierna las visualizaciones del CTQ; MSA y comparativo permanecen anclados a su contexto. Tabla de detalle o tooltip: subgrupo, valor, señal, límites. Colores de desempeño semánticos, no decorativos.

## Control, análisis y límites

- Capacidad: Cp/Cpk usan R̄/d2; Pp/Ppk usan desviación global (muestral). Los índices necesitan una interpretación condicionada a estabilidad, sistema de medición y distribución.
- MSA: estudio cruzado balanceado de 10 piezas, 3 operadores, 3 réplicas, modelo aleatorio ANOVA; componentes de varianza negativos truncados a cero. %GRR de variación de estudio, % tolerancia y ndc se documentan por separado.
- SPC: regla de un punto fuera de 3σ; cero señales no demuestra estabilidad completa. Analizar tendencias, autocorrelación y secuencias en aplicación real.
- Se observan 125 lecturas por fase: cero defectos no significa que la tasa real sea cero. DPMO corresponde a una sola oportunidad por lectura y no es resultado real.
- Reproducir con `python analisis_six_sigma.py` (NumPy). Se generan CSV, JSON y dashboard despliegue local. `quality_summary.json` registra verificaciones de conteos, ANOVA, histogramas y capacidad.

**No se presenta como archivo Power BI nativo ni como dato de una empresa.** El dashboard web integra el prototipo compacto y los archivos de preparación del modelo.
