"""Generate the local PBIP semantic model from the Stage 8B/8C definitions."""
from pathlib import Path
import csv,json,re,uuid

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
PROJECT=HERE/"project"
MODEL=PROJECT/"Zippto Night Owl.SemanticModel"
B=ROOT/"stage8b"
C=ROOT/"stage8c"
QUERY=B/"power_query"

def write_json(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
def read_csv(path):
    with path.open(encoding="utf-8-sig",newline="") as f: return list(csv.DictReader(f))
def uid(s): return str(uuid.uuid5(uuid.NAMESPACE_URL,"zippto-night-owl/"+s))

deps={
 "pRoot":[],"fnCsv":["pRoot"],"fnKey":[],"fnIst":[],
 "CityMapping":["fnCsv","fnKey"],"DimCity":["CityMapping","fnKey"],
 "DimCustomer":["fnCsv","fnKey"],"DimStore":["fnCsv","fnKey"],"DimRider":["fnCsv","fnKey"],
 "DimTime":["fnKey"],"CostConfig":["pRoot"],"CostRiderByHour":["fnCsv","fnKey"],
 "FactAssignment":["fnCsv","fnKey","DimCustomer"],"DimExperiment":["FactAssignment","fnKey"],
 "FactOrders":["fnCsv","fnKey","fnIst","FactAssignment","CostRiderByHour"],
 "FactRefunds":["fnCsv","fnKey","fnIst","FactAssignment"],"DimDate":["FactOrders","fnKey"],
 "FactStoreNightCost":["DimStore","FactOrders","CostConfig","fnKey"],
 "FactFixedCostAllocation":["FactOrders","FactStoreNightCost","fnKey"],
 "Stage2RowFlow":["fnCsv","fnKey"],"Stage3MetricReference":["fnCsv","fnKey"],
 "Stage5Statistics":["fnCsv","fnKey"],"Stage5WeeklyContrasts":["fnCsv","fnKey"],
 "Stage5Weekly":["fnCsv","fnKey"],"Stage5Novelty":["pRoot"]}
loaded=["FactOrders","FactRefunds","FactAssignment","FactStoreNightCost","FactFixedCostAllocation",
 "DimDate","DimTime","DimCity","DimCustomer","DimStore","DimRider","DimExperiment",
 "CostConfig","CostRiderByHour","Stage2RowFlow","Stage3MetricReference",
 "Stage5Statistics","Stage5Weekly","Stage5WeeklyContrasts","Stage5Novelty"]
types={"text":"string","int":"int64","logical":"boolean","date":"dateTime","time":"dateTime",
       "datetime":"dateTime","currency":"decimal","number":"double"}
def m_source(name):
    path=C/"Stage5Novelty.pq" if name=="Stage5Novelty" else QUERY/(name+".pq")
    if name=="pRoot": return json.dumps(ROOT.as_posix(),ensure_ascii=False)
    return path.read_text(encoding="utf-8-sig").strip()
def inline_m(name):
    order=[]; seen=set()
    def visit(n):
        if n in seen: return
        seen.add(n)
        for d in deps[n]: visit(d)
        order.append(n)
    visit(name)
    result = 'Table.AddColumn(DimCustomer,"SignupMonth",each Date.StartOfMonth([signup_date]),type date)' if name=="DimCustomer" else name
    return "let\n"+",\n".join("    "+n+" = "+m_source(n).replace("\n","\n    ") for n in order)+"\nin\n    "+result
def dax_expr(expr,name):
    expr=re.sub(r"\bC\b","ControlValue",expr)
    expr=re.sub(r"\bT\b","TreatmentValue",expr)
    if name=="Conversion Z P Value": expr=re.sub(r"\bP\b","PooledRate",expr)
    return expr

dictionary=read_csv(B/"column_dictionary.csv")
measures=[]
for file in sorted((C/"definitions").glob("*.json")):
    for name,expr,fmt,desc in json.loads(file.read_text(encoding="utf-8-sig")):
        measures.append({"name":name,"expression":dax_expr(expr,name),"formatString":fmt,
                         "description":desc,"lineageTag":uid("measure/"+name)})
extra=[
 ("Night Only Customers","VAR People = CALCULATETABLE(VALUES(FactOrders[customer_id]), KEEPFILTERS(DimDate[IsSinceLaunch] = TRUE())) RETURN COALESCE(COUNTROWS(FILTER(People, [Night Orders] > 0 && [Day Orders] = 0)), 0)","#,0"),
 ("Day Only Customers","VAR People = CALCULATETABLE(VALUES(FactOrders[customer_id]), KEEPFILTERS(DimDate[IsSinceLaunch] = TRUE())) RETURN COALESCE(COUNTROWS(FILTER(People, [Day Orders] > 0 && [Night Orders] = 0)), 0)","#,0"),
 ("Mixed Period Customers","VAR People = CALCULATETABLE(VALUES(FactOrders[customer_id]), KEEPFILTERS(DimDate[IsSinceLaunch] = TRUE())) RETURN COALESCE(COUNTROWS(FILTER(People, [Night Orders] > 0 && [Day Orders] > 0)), 0)","#,0"),
 ("Night Contribution Margin",'CALCULATE([Contribution Margin], KEEPFILTERS(DimTime[Period] = "Night"))',"₹#,0.00"),
 ("Day Contribution Margin",'CALCULATE([Contribution Margin], KEEPFILTERS(DimTime[Period] = "Day"))',"₹#,0.00"),
 ("Night Variable Contribution",'CALCULATE([Net Revenue] - [Total Variable Costs], KEEPFILTERS(DimTime[Period] = "Night"))',"₹#,0.00"),
 ("Break-even Night Orders",'IF([Operational Cost Scope Valid] && NOT ISFILTERED(DimTime), VAR N = [Night Orders] VAR V = DIVIDE([Night Variable Contribution], N) VAR F = CALCULATE([Night Store Cost], KEEPFILTERS(DimTime[Period] = "Night")) RETURN IF(V > 0, ROUNDUP(DIVIDE(F, V), 0), BLANK()), BLANK())',"#,0"),
 ("Additional Night Orders to Break Even",'IF(NOT ISBLANK([Break-even Night Orders]), MAX(0, [Break-even Night Orders] - [Night Orders]), BLANK())',"#,0"),
 ("Scheduled Rider Cost per Order",'LOOKUPVALUE(CostRiderByHour[rider_cost_per_order], CostRiderByHour[hour], SELECTEDVALUE(DimTime[Hour]))',"₹#,0.00")
]
for name,expr,fmt in extra:
    measures.append({"name":name,"expression":expr,"formatString":fmt,"lineageTag":uid("measure/"+name),
                     "description":"Stage 8D display measure."})
extra2=[
 ("Customers by Period Segment",'SWITCH(SELECTEDVALUE(CustomerPeriodSegments[Segment]), "Night only", [Night Only Customers], "Day only", [Day Only Customers], "Both", [Mixed Period Customers], BLANK())',"#,0"),
 ("Waterfall Amount",'IF([Operational Cost Scope Valid], SWITCH(SELECTEDVALUE(CostBridge[Step]), "Net revenue", [Net Revenue], "Rider cost", -[Rider Cost], "Packaging cost", -[Packaging Cost], "Night store cost", -[Night Store Cost], BLANK()), BLANK())',"₹#,0.00"),
 ("Order Share by Period",'DIVIDE([Delivered Orders], CALCULATE([Delivered Orders], REMOVEFILTERS(DimTime[Period])))',"0.00%"),
 ("Night Margin per Order",'CALCULATE([Contribution Margin per Order], KEEPFILTERS(DimTime[Period] = "Night"))',"₹#,0.00")]
for name,expr,fmt in extra2:
    measures.append({"name":name,"expression":expr,"formatString":fmt,"lineageTag":uid("measure/"+name),
                     "description":"Stage 8D display measure."})
tables=[]
for name in loaded:
    cols=[{"name":r["Column"],"dataType":types[r["Type"]],"sourceColumn":r["Column"],
           "summarizeBy":"none","lineageTag":uid(name+"/"+r["Column"])}
          for r in dictionary if r["Table"]==name]
    if name=="Stage5Novelty":
        raw=json.loads((ROOT/"stage5/novelty_tests.json").read_text(encoding="utf-8-sig"))
        cols=[{"name":k,"dataType":"double","sourceColumn":k,"summarizeBy":"none",
               "lineageTag":uid(name+"/"+k)} for k in raw]
    if name=="DimCustomer":
        cols.append({"name":"SignupMonth","dataType":"dateTime","sourceColumn":"SignupMonth","summarizeBy":"none",
                     "formatString":"mmm yyyy","lineageTag":uid("DimCustomer/SignupMonth")})
    if not cols: raise ValueError("Missing columns: "+name)
    table={"name":name,"lineageTag":uid(name),"columns":cols,
           "partitions":[{"name":name,"mode":"import","source":{"type":"m","expression":inline_m(name).splitlines()}}]}
    if name=="FactOrders": table["measures"]=measures
    tables.append(table)
tables.append({"name":"FrequencyBands","lineageTag":uid("FrequencyBands"),
 "columns":[{"name":n,"dataType":t,"type":"calculatedTableColumn","sourceColumn":"["+n+"]","summarizeBy":"none"}
            for n,t in [("Band","string"),("MinOrders","int64"),("MaxOrders","int64")]],
 "partitions":[{"name":"FrequencyBands","mode":"import","source":{"type":"calculated",
 "expression":'DATATABLE("Band", STRING, "MinOrders", INTEGER, "MaxOrders", INTEGER, {{"1",1,1},{"2–3",2,3},{"4–5",4,5},{"6+",6,2147483647}})'}}]})
def calculated_table(name,columns,expression):
    return {"name":name,"lineageTag":uid(name),
      "columns":[{"name":n,"dataType":t,"type":"calculatedTableColumn","sourceColumn":"["+n+"]",
                  "summarizeBy":"none"} for n,t in columns],
      "partitions":[{"name":name,"mode":"import","source":{"type":"calculated","expression":expression}}]}
tables.append(calculated_table("CostBridge",[("Step","string"),("StepOrder","int64")],
    'DATATABLE("Step", STRING, "StepOrder", INTEGER, {{"Net revenue",1},{"Rider cost",2},{"Packaging cost",3},{"Night store cost",4}})'))
tables.append(calculated_table("CustomerPeriodSegments",[("Segment","string"),("SegmentOrder","int64")],
    'DATATABLE("Segment", STRING, "SegmentOrder", INTEGER, {{"Night only",1},{"Day only",2},{"Both",3}})'))
for table,field,sort in [("CostBridge","Step","StepOrder"),("CustomerPeriodSegments","Segment","SegmentOrder"),
                         ("FrequencyBands","Band","MinOrders")]:
    next(c for t in tables if t["name"]==table for c in t["columns"] if c["name"]==field)["sortByColumn"]=sort
relationships=[]
for r in read_csv(B/"relationships.csv"):
    relationships.append({"name":uid("relationship/"+r["To"]+"/"+r["ToColumn"]),
        "fromTable":r["To"],"fromColumn":r["ToColumn"],"toTable":r["From"],"toColumn":r["FromColumn"],
        "crossFilteringBehavior":"oneDirection","isActive":True})
model={"name":"Zippto Night Owl","compatibilityLevel":1600,
       "model":{"culture":"en-US","defaultMode":"import","tables":tables,"relationships":relationships}}
write_json(MODEL/"model.bim",model)
write_json(MODEL/"definition.pbism",{"$schema":"https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json","version":"4.2","settings":{}})
print(f"Generated {len(tables)} tables, {len(measures)} measures and {len(relationships)} relationships.")

