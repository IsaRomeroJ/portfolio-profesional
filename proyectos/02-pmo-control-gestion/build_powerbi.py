"""Generate a portable native Power BI Project (PBIP + PBIR + TMSL) with embedded source CSVs.
All tables, relationships, measures and native visuals are authored; Desktop runtime refresh
and Save as PBIX must be tested separately. No machine paths, credentials, or external connectors.
"""
from pathlib import Path
import csv,json,base64,uuid,hashlib,io
R=Path(__file__).resolve().parent; OUT=R/"power-bi"; OUT.mkdir(exist_ok=True)
name="PMO Intelligence"; rep=OUT/(name+".Report"); sem=OUT/(name+".SemanticModel"); definition=rep/"definition"
def dump(p,obj):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding="utf-8")
def uid(s):return hashlib.sha1(s.encode()).hexdigest()[:20]
def lineage(s):return str(uuid.uuid5(uuid.NAMESPACE_URL,"isabel-romero/pmo/"+s))
def schema(t,v):return f"https://developer.microsoft.com/json-schemas/fabric/item/report/{t}/{v}/schema.json"
def csvdata(n):return (R/n).read_bytes()
def rows_from(raw):return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
def csvbytes(rows):
 buf=io.StringIO();w=csv.DictWriter(buf,fieldnames=list(rows[0]),lineterminator="\n");w.writeheader();w.writerows(rows);return buf.getvalue().encode()
monthrows=[{"month":f"{y}-{m:02d}","date":f"{y}-{m:02d}-01","year":y} for y in range(2023,2027) for m in range(1,13)]
definitions=[
 ("Dim_Proyecto","dim_project.csv",{"priority":"int64","complexity":"int64","planned_months":"int64","bac_clp":"int64"}),
 ("Fact_Corte","fact_snapshot.csv",{}),
 ("Fact_Flujo","fact_monthly_flow.csv",{}),
 ("Fact_Riesgo","fact_risk.csv",{"likelihood":"int64","impact":"int64","score":"int64"}),
 ("Fact_Hito","fact_milestone.csv",{"weight":"double"}),
 ("Fact_Prueba","forecast_backtest.csv",{"actual_ratio":"double","baseline_ratio":"double","ridge_ratio":"double"}),
 ("Fact_Pronostico","forecast_eac.csv",{}),
 ("Fact_Plan","fact_project_plan.csv",{"duration_days":"int64","delay_days":"int64","completed_tasks":"int64","total_tasks":"int64","overdue_open_tasks":"int64","critical_open_tasks":"int64"}),
 ("Fact_Tarea","fact_schedule.csv",{"duration_days":"int64","float_days":"int64","progress_pct":"double","variance_days":"int64"}),
 ("Fact_Dependencia","fact_dependency.csv",{"lag_days":"int64"}),
 ("Fact_Cambio","fact_change.csv",{"impact_days":"int64"}),
 ("Fact_RAID","fact_raid.csv",{}),
 ("Dim_Mes",csvbytes(monthrows),{"date":"dateTime","year":"int64"}),
 ("Selector_Corte",csvbytes([{"month":x["month"]} for x in monthrows]),{}),
]
tables=[];types_map={}; data_map={}
def modeltype(c,override):
 if c in override:return override[c]
 if c.endswith("_clp") or c in ("overdue_milestones","high_risks"):return "int64"
 if c in ("cpi","spi","progress","plan_progress"):return "double"
 if c in ("baseline_start","baseline_finish","forecast_start","forecast_finish","actual_start","actual_finish","early_start","early_finish","late_start","late_finish","cutoff","requested_at","due"):return "dateTime"
 return "string"
def mt(t):return {"int64":"Int64.Type","double":"type number","dateTime":"type date","string":"type text"}[t]
for table,path,override in definitions:
 raw=csvdata(path) if isinstance(path,str) else path;rows=rows_from(raw);fields=list(rows[0]); enc=base64.b64encode(raw).decode(); types={c:modeltype(c,override) for c in fields}
 # Dim_Proyecto baseline_finish is an ISO month, not a day.
 if table=="Dim_Proyecto":types["baseline_finish"]="string"
 data_map[table]=rows;types_map[table]=types
 columns=[]
 for c,t in types.items():
  col={"name":c,"dataType":t,"sourceColumn":c,"summarizeBy":"none","lineageTag":lineage(table+"."+c)}
  if t=="dateTime":col["formatString"]="yyyy-MM-dd"
  if t in ("double","int64"):col["formatString"]="#,0" if t=="int64" else "0.00"
  columns.append(col)
 datecols=[c for c,t in types.items() if t=="dateTime"]
 typespec=", ".join('{"'+k+'", '+mt(v)+'}' for k,v in types.items())
 nullstep='    Nulos = Table.ReplaceValue(Encabezados, "", null, Replacer.ReplaceValue, {'+', '.join('"'+c+'"' for c in datecols)+'}),' if datecols else ""
 m=["let",'    CSV = Csv.Document(Binary.FromText("'+enc+'", BinaryEncoding.Base64), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),','    Encabezados = Table.PromoteHeaders(CSV, [PromoteAllScalars=true]),']
 if nullstep:m.append(nullstep)
 m+=['    Tipos = Table.TransformColumnTypes('+("Nulos" if datecols else "Encabezados")+', {'+typespec+'}, "en-US")','in','    Tipos']
 tables.append({"name":table,"lineageTag":lineage(table),"columns":columns,"partitions":[{"name":table,"mode":"import","source":{"type":"m","expression":m}}]})
rel=[]
def relationship(f,fc,t,tc):
 rel.append({"name":lineage(f+"."+fc+"->"+t+"."+tc),"fromTable":f,"fromColumn":fc,"toTable":t,"toColumn":tc,"crossFilteringBehavior":"oneDirection"})
for t in types_map:
 if t.startswith("Fact_"):relationship(t,"project_id","Dim_Proyecto","project_id")
for t in ["Fact_Corte","Fact_Flujo","Fact_Riesgo"]:relationship(t,"month","Dim_Mes","month")
measures={}
def M(n,expr,fmt="#,0",desc=""):
 measures[n]={"name":n,"expression":expr,"formatString":fmt,"description":desc or "Indicador del escenario demostrativo PMO.","lineageTag":lineage("measure/"+n)}
M("Corte","MAX('Selector_Corte'[month])","", "Mayor período seleccionado; por defecto 2026-12. Selector independiente de la curva S.")
M("Proyectos al corte","CALCULATE(DISTINCTCOUNT('Fact_Corte'[project_id]), TREATAS({[Corte]}, 'Dim_Mes'[month]))")
for n,c in [("BAC","bac_clp"),("PV","pv_clp"),("EV","ev_clp"),("AC","ac_clp"),("EAC","eac_clp"),("Riesgos altos","high_risks"),("Hitos vencidos","overdue_milestones")]:
 M(n,f"CALCULATE(SUM('Fact_Corte'[{c}]), TREATAS({{[Corte]}}, 'Dim_Mes'[month]))")
for n,expr,fmt in [("CPI","DIVIDE([EV], [AC])","0.00"),("SPI","DIVIDE([EV], [PV])","0.00"),("CV","[EV] - [AC]","#,0"),("SV","[EV] - [PV]","#,0"),("VAC","[BAC] - [EAC]","#,0"),("Desviación EAC","DIVIDE([EAC] - [BAC], [BAC])","0.0%"),("Avance ganado","DIVIDE([EV], [BAC])","0.0%"),("Avance plan","DIVIDE([PV], [BAC])","0.0%")]:M(n,expr,fmt)
for n in ("BAC","PV","EV","AC","EAC","VAC"):M(n+" MM",f"DIVIDE([{n}], 1000000)","#,0.0")
for n,c in [("PV mensual","pv_month_clp"),("EV mensual","ev_month_clp"),("AC mensual","ac_month_clp")]:
 M(n,f"SUM('Fact_Flujo'[{c}])")
 M(n.replace("mensual","acum MM"),f"VAR m = MAX('Dim_Mes'[month]) RETURN IF(m <= [Corte], DIVIDE(CALCULATE([{n}], FILTER(ALL('Dim_Mes'), 'Dim_Mes'[month] <= m)), 1000000))","#,0.0")
M("Riesgos al corte","CALCULATE(COUNTROWS('Fact_Riesgo'), TREATAS({[Corte]}, 'Dim_Mes'[month]))")
M("Hitos retrasados as-of","VAR c = [Corte] RETURN COUNTROWS(FILTER('Fact_Hito', 'Fact_Hito'[baseline_month] < c && (ISBLANK('Fact_Hito'[actual_month_observed]) || 'Fact_Hito'[actual_month_observed] > c)))")
M("MAE EVM pp","100 * AVERAGEX('Fact_Prueba', ABS('Fact_Prueba'[actual_ratio] - 'Fact_Prueba'[baseline_ratio]))","0.00")
M("MAE Ridge pp","100 * AVERAGEX('Fact_Prueba', ABS('Fact_Prueba'[actual_ratio] - 'Fact_Prueba'[ridge_ratio]))","0.00")
M("EAC analítico MM","DIVIDE(SUM('Fact_Pronostico'[modeled_eac_clp]),1000000)","#,0.0")
M("Proyectos planificación","COUNTROWS('Fact_Plan')")
M("Tareas","COUNTROWS('Fact_Tarea')")
M("Críticas abiertas","SUM('Fact_Plan'[critical_open_tasks])")
M("Vencidas abiertas","SUM('Fact_Plan'[overdue_open_tasks])")
M("Tareas cerradas","SUM('Fact_Plan'[completed_tasks])")
M("Proyectos retrasados","COUNTROWS(FILTER('Fact_Plan', 'Fact_Plan'[delay_days] > 0))")
M("Desviación plazo promedio","AVERAGE('Fact_Plan'[delay_days])","0.0")
M("Solicitudes de cambio","COUNTROWS('Fact_Cambio')")
M("RAID abiertos","COUNTROWS('Fact_RAID')")
M("Exposición cambio MM","DIVIDE(SUM('Fact_Cambio'[impact_cost_clp]),1000000)","#,0.0")
# Place measures in project dimension to preserve a dedicated, easy-to-find list.
tables[0]["measures"]=list(measures.values())
model={"name":"PMO Intelligence","id":lineage("database"),"compatibilityLevel":1600,"model":{"culture":"es-CL","defaultPowerBIDataSourceVersion":"powerBI_V3","sourceQueryCulture":"en-US","dataAccessOptions":{"legacyRedirects":True,"returnErrorValuesAsNull":False},"tables":tables,"relationships":rel,"annotations":[{"name":"PBI_QueryOrder","value":json.dumps([t["name"] for t in tables])},{"name":"__PBI_TimeIntelligenceEnabled","value":"0"}]}}
dump(sem/"model.bim",model)
dump(sem/"definition.pbism",{"$schema":"https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json","version":"4.0","settings":{"qnaEnabled":False}})
dump(OUT/(name+".pbip"),{"$schema":"https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json","version":"1.0","artifacts":[{"report":{"path":name+".Report"}}],"settings":{"enableAutoRecovery":True}})
dump(rep/"definition.pbir",{"$schema":schema("definitionProperties","2.0.0"),"version":"4.0","datasetReference":{"byPath":{"path":"../"+name+".SemanticModel"}}})
dump(definition/"version.json",{"$schema":schema("definition/versionMetadata","1.0.0"),"version":"2.0.0"})
dump(definition/"report.json",{"$schema":schema("definition/report","3.0.0"),"themeCollection":{}})
# Native visual composition. Each PBIR object is independently inspectable in Git.
pages=[];bindings=[];viscount=0
def page(key,label):
 pid=uid("page/"+key);pages.append(pid);d=definition/"pages"/pid
 dump(d/"page.json",{"$schema":schema("definition/page","2.0.0"),"name":pid,"displayName":label,"displayOption":"FitToPage","height":900,"width":1440});return d
def proj(table,field,kind="Column"):
 assert table in types_map and (field in types_map[table] if kind=="Column" else table=="Dim_Proyecto" and field in measures),(table,field)
 bindings.append((table,field,kind))
 return {"field":{kind:{"Expression":{"SourceRef":{"Entity":table}},"Property":field}},"queryRef":table+"."+field,"nativeQueryRef":field}
def C(t,k):return proj(t,k)
def D(n):return proj("Dim_Proyecto",n,"Measure")
def lit(v):return {"expr":{"Literal":{"Value":v}}}
def quote(s):return "'"+s.replace("'","''")+"'"
def visual(p,key,typ,x,y,w,h,title,roles,objects=None):
 global viscount
 vid=uid(p.name+"/"+key);viscount+=1
 v={"visualType":typ,"query":{"queryState":{k:{"projections":val} for k,val in roles.items()}},"drillFilterOtherVisuals":True,"visualContainerObjects":{"title":[{"properties":{"show":lit("true"),"text":lit(quote(title))}}]}}
 if objects:v["objects"]=objects
 dump(p/"visuals"/vid/"visual.json",{"$schema":schema("definition/visualContainer","2.7.0"),"name":vid,"position":{"x":x,"y":y,"z":viscount*1000,"height":h,"width":w,"tabOrder":viscount*1000},"visual":v})
def slicer(p,k,t,c,x,w,title):
 visual(p,k,"slicer",x,14,w,78,title,{"Values":[C(t,c)]},{"data":[{"properties":{"mode":lit("'Dropdown'")}}],"header":[{"properties":{"show":lit("true"),"text":lit(quote(title))}}]})
def filters(p,cut=True):
 slicer(p,"program","Dim_Proyecto","program_name",16,290,"Programa");slicer(p,"project","Dim_Proyecto","project_id",315,285,"Proyecto")
 if cut:slicer(p,"cut","Selector_Corte","month",610,230,"Corte (último seleccionado)")
def cards(p,items,y=104):
 n=len(items);w=(1408-(n-1)*10)//n
 for i,(k,title) in enumerate(items):visual(p,"card_"+str(i),"card",16+i*(w+10),y,w,112,title,{"Values":[D(k)]})
def table(p,key,title,x,y,w,h,fields):visual(p,key,"tableEx",x,y,w,h,title,{"Values":fields})
def chart(p,key,typ,title,x,y,w,h,cat,ms):visual(p,key,typ,x,y,w,h,title,{"Category":[cat],"Y":ms})
p=page("exec","01 | Control ejecutivo EVM");filters(p);cards(p,[("Proyectos al corte","Cartera al corte"),("BAC MM","Presupuesto base · MM CLP"),("AC MM","Costo acumulado · MM CLP"),("CPI","Eficiencia de costo"),("SPI","Desempeño plazo"),("EAC MM","Costo final estimado · MM CLP")])
chart(p,"curve","lineChart","Curva S · PV / EV / AC acumulados (MM CLP)",16,226,700,285,C("Dim_Mes","month"),[D("PV acum MM"),D("EV acum MM"),D("AC acum MM")])
chart(p,"programvac","barChart","Desviación de costo previsto (VAC · MM CLP)",726,226,698,285,C("Dim_Proyecto","program_name"),[D("VAC MM")])
table(p,"matrix","Matriz de control de cartera · corte seleccionado",16,521,1408,363,[C("Dim_Proyecto","project_id"),C("Dim_Proyecto","program_name"),D("BAC MM"),D("PV MM"),D("EV MM"),D("AC MM"),D("CPI"),D("SPI"),D("EAC MM"),D("VAC MM"),D("Riesgos altos"),D("Hitos vencidos")])
p=page("plan","02 | Planificación CPM (31-12-2026)");filters(p,False);cards(p,[("Proyectos planificación","Proyectos"),("Tareas","Actividades EDT"),("Proyectos retrasados","Proyectos con retraso"),("Críticas abiertas","Críticas abiertas"),("Vencidas abiertas","Vencidas abiertas"),("Tareas cerradas","Tareas cerradas")])
chart(p,"delay","barChart","Desviación media de plazo por programa (días)",16,226,530,260,C("Dim_Proyecto","program_name"),[D("Desviación plazo promedio")])
table(p,"plan","Línea base vs fechas previstas · proyecto",556,226,868,260,[C("Fact_Plan","project_id"),C("Fact_Plan","baseline_finish"),C("Fact_Plan","forecast_finish"),C("Fact_Plan","delay_days"),C("Fact_Plan","overdue_open_tasks"),C("Fact_Plan","critical_open_tasks")])
table(p,"wbs","EDT · fechas, holgura, predecesoras y avance (filtrar proyecto)",16,496,1408,388,[C("Fact_Tarea","project_id"),C("Fact_Tarea","wbs"),C("Fact_Tarea","task"),C("Fact_Tarea","predecessors"),C("Fact_Tarea","baseline_start"),C("Fact_Tarea","baseline_finish"),C("Fact_Tarea","forecast_finish"),C("Fact_Tarea","float_days"),C("Fact_Tarea","critical"),C("Fact_Tarea","progress_pct"),C("Fact_Tarea","status")])
p=page("risk","03 | Riesgos, hitos y cambios");filters(p);cards(p,[("Riesgos al corte","Riesgos evaluados"),("Riesgos altos","Riesgos altos"),("Hitos vencidos","Hitos vencidos al corte"),("Solicitudes de cambio","Solicitudes (dic 2026)"),("RAID abiertos","RAID abiertos (dic 2026)"),("Exposición cambio MM","Exposición cambios · MM CLP")])
chart(p,"riskcat","columnChart","Riesgo por categoría al corte",16,226,520,270,C("Fact_Riesgo","category"),[D("Riesgos al corte")])
table(p,"riskdetail","Registro de riesgos (incluye historial)",546,226,878,270,[C("Fact_Riesgo","month"),C("Fact_Riesgo","project_id"),C("Fact_Riesgo","category"),C("Fact_Riesgo","likelihood"),C("Fact_Riesgo","impact"),C("Fact_Riesgo","score"),C("Fact_Riesgo","response")])
table(p,"change","Solicitudes de cambio no aprobadas · corte fijo",16,506,704,378,[C("Fact_Cambio","project_id"),C("Fact_Cambio","category"),C("Fact_Cambio","impact_days"),C("Fact_Cambio","impact_cost_clp"),C("Fact_Cambio","status"),C("Fact_Cambio","owner_role")])
table(p,"raid","RAID · acciones abiertas · corte fijo",730,506,694,378,[C("Fact_RAID","project_id"),C("Fact_RAID","type"),C("Fact_RAID","priority"),C("Fact_RAID","owner_role"),C("Fact_RAID","due"),C("Fact_RAID","action")])
p=page("forecast","04 | Forecast (prueba temporal y corte fijo)");filters(p,False);cards(p,[("MAE EVM pp","MAE EVM · pp BAC"),("MAE Ridge pp","MAE Ridge · pp BAC"),("EAC analítico MM","EAC analítico · MM CLP")])
table(p,"backtest","Holdout temporal · comparación contra valor ganado",16,226,1408,292,[C("Fact_Prueba","project_id"),C("Fact_Prueba","snapshot_month"),C("Fact_Prueba","finish_month"),C("Fact_Prueba","actual_ratio"),C("Fact_Prueba","baseline_ratio"),C("Fact_Prueba","ridge_ratio")])
table(p,"forecast","Pronóstico al corte fijo 2026-12 · proyectos elegibles",16,528,1408,356,[C("Fact_Pronostico","project_id"),C("Fact_Pronostico","forecast_cut"),C("Fact_Pronostico","bac_clp"),C("Fact_Pronostico","ac_clp"),C("Fact_Pronostico","evm_eac_clp"),C("Fact_Pronostico","modeled_eac_clp"),C("Fact_Pronostico","range_low_clp"),C("Fact_Pronostico","range_high_clp")])
dump(definition/"pages"/"pages.json",{"$schema":schema("definition/pagesMetadata","1.0.0"),"pageOrder":pages,"activePageName":pages[0]})
(OUT/".gitignore").write_text("**/.pbi/localSettings.json\n**/.pbi/cache.abf\n**/.pbi/editorSettings.json\n**/.pbi/unappliedChanges.json\n",encoding="utf-8")
# Static validation: JSON can be parsed, references exist, dimension keys unique, all facts relate,
# all embedded CSV data reconstruct to row counts; no engine or DAX execution is claimed.
assert len({x["project_id"] for x in data_map["Dim_Proyecto"]})==96
keys={x["project_id"] for x in data_map["Dim_Proyecto"]};monthkeys={x["month"] for x in data_map["Dim_Mes"]}
assert all(all(x["project_id"] in keys for x in rows) for t,rows in data_map.items() if t.startswith("Fact_"))
assert all(all(x["month"] in monthkeys for x in data_map[t]) for t in ["Fact_Corte","Fact_Flujo","Fact_Riesgo"])
for f in OUT.rglob("*"):
 if f.suffix in (".json",".pbir",".pbism",".pbip",".bim"):json.loads(f.read_text(encoding="utf-8"))
latest=[x for x in data_map["Fact_Corte"] if x["month"]=="2026-12"]; nums={key:sum(int(x[key]) for x in latest) for key in ["bac_clp","pv_clp","ev_clp","ac_clp","eac_clp"]}
expected=json.loads((R/"validation.json").read_text(encoding="utf-8"))["latest"];assert all(nums[k]==expected[k] for k in nums)
dump(OUT/"static_validation.json",{"format":"PBIP + PBIR + TMSL model.bim (Power BI native project source)","native_runtime_status":"NOT_RUN — Desktop not validated; do not claim PBIX","tables":len(tables),"relationships":len(rel),"measures":len(measures),"pages":len(pages),"visuals":viscount,"bindings":len(bindings),"rows":{t:len(r) for t,r in data_map.items()},"latest_reference":nums,"checks":{"json_parse":True,"field_references":True,"project_fk":True,"month_fk":True,"reconcile_source_totals":True,"no_external_data_source":True}})
print(f"PBIP generated: {len(tables)} tables, {len(rel)} relations, {len(measures)} DAX measures, {len(pages)} pages, {viscount} native visuals.")
