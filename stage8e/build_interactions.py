"""Author Stage 8E PBIR interactions in a new copy. Never overwrite an existing project."""
from pathlib import Path
import argparse, copy, json, uuid, shutil

H=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument("--output",type=Path,default=H/"project")
args=parser.parse_args()
dest=args.output.resolve()
src=H.parent/"stage8d/project"
if dest.exists(): raise SystemExit(f"Refusing to overwrite {dest}")
shutil.copytree(src,dest)
report=dest/"Zippto Night Owl.Report/definition"
pages=report/"pages"
modelpath=dest/"Zippto Night Owl.SemanticModel/model.bim"
def load(p): return json.loads(p.read_text(encoding="utf-8-sig"))
def write(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def uid(s): return uuid.uuid5(uuid.NAMESPACE_URL,"zippto-stage8e/"+s).hex[:20]
BASE="https://developer.microsoft.com/json-schemas/fabric/item/report/definition/"
def lit(s): return {"expr":{"Literal":{"Value":s}}}
def text(s): return lit("'"+s.replace("'","''")+"'")
def color(s): return {"solid":{"color":text(s)}}
def props(**kw): return [{"properties":kw}]
def field(t,c,kind="Column"):
    return {kind:{"Expression":{"SourceRef":{"Entity":t}},"Property":c}}
def projection(t,c,kind="Column"):
    return {"field":field(t,c,kind),"queryRef":t+"."+c,"nativeQueryRef":c}
def visual(name,box,v,z=500000):
    x,y,w,h=box
    return {"$schema":BASE+"visualContainer/2.4.0/schema.json","name":name,
            "position":{"x":x,"y":y,"width":w,"height":h,"z":z,"tabOrder":z},"visual":v}
def savevis(pid,v): write(pages/pid/"visuals"/v["name"]/"visual.json",v)
def textbox(name,box,heading,body):
    runs=[{"textRuns":[{"value":heading,"textStyle":{"fontFamily":"Segoe UI Semibold","fontSize":"14pt","color":"#0A0F1E"}}]},
          {"textRuns":[{"value":body,"textStyle":{"fontFamily":"Segoe UI","fontSize":"11pt","color":"#334155"}}]}]
    return visual(name,box,{"visualType":"textbox","objects":{"general":props(paragraphs=runs)}})
def button(name,box,label,action,target=None,active=False):
    bg="#FF5722" if active else "#263349"
    v={"visualType":"actionButton","objects":{
        "text":[{"properties":{"show":lit("true")}},
                {"properties":{"text":text(label),"fontSize":lit("11D"),"fontColor":color("#0A0F1E" if active else "#FFFFFF"),
                               "horizontalAlignment":text("center")},"selector":{"id":"default"}}],
        "icon":props(show=lit("false")),"fill":[{"properties":{"show":lit("true")}},
                {"properties":{"fillColor":color(bg)},"selector":{"id":"default"}}],
        "outline":props(show=lit("false")),
        "shape":[{"properties":{"tileShape":text("rectangleRounded"),"roundEdge":lit("8L")}},
                 {"properties":{"tileShape":text("rectangleRounded")},"selector":{"id":"default"}}]},
        "visualContainerObjects":{"background":props(show=lit("false")),
            "border":props(show=lit("false")),"visualLink":props(show=lit("true"),type=text(action),
               tooltip=text(label),**({"navigationSection":text(target)} if target else {}))}}
    return visual(name,box,v)
def slicer(pid,label,t,c,box,mode="Dropdown"):
    v={"visualType":"slicer","query":{"queryState":{"Values":{"projections":[projection(t,c)]}}},
       "objects":{"data":props(mode=text(mode)),"header":props(show=lit("true"),text=text(label))},
       "visualContainerObjects":{"padding":props(top=lit("8D"),bottom=lit("8D"),left=lit("8D"),right=lit("8D"))},
       "syncGroup":{"groupName":"Zippto"+label.replace(" ",""),"fieldChanges":True,"filterChanges":True}}
    return visual(uid(pid+"/slicer/"+label),box,v,400000)
def card(name,box,measure,title):
    v={"visualType":"cardVisual","query":{"queryState":{"Data":{"projections":[projection("FactOrders",measure,"Measure")]}}},
       "visualContainerObjects":{"title":props(show=lit("true"),text=text(title),fontColor=color("#0A0F1E")),
           "background":props(show=lit("true"),color=color("#FFFFFF"))}}
    return visual(name,box,v)
def table(name,box,fields,title):
    v={"visualType":"tableEx","query":{"queryState":{"Values":{"projections":[projection(*f) for f in fields]}}},
       "visualContainerObjects":{"title":props(show=lit("true"),text=text(title),fontColor=color("#0A0F1E")),
           "background":props(show=lit("true"),color=color("#FFFFFF"))}}
    return visual(name,box,v)
def measure(m): return ("FactOrders",m,"Measure")
def col(t,c): return (t,c,"Column")

meta=load(pages/"pages.json")
original=meta["pageOrder"][:]
names=[load(pages/p/"page.json")["displayName"] for p in original]
labels=["Home · Overview","Demand","Economics","Customers","Operations","Experiment"]
citydetail=uid("city-detail"); storedetail=uid("store-detail")
tips={k:uid("tooltip/"+k) for k in ["City","Hourly","Period","Customer","Delivery","Experiment"]}
tipdata={
 "City":("City performance",["Delivered Orders","Net GMV","Contribution Margin per Order"],
         "Net GMV subtracts original-order refunds. Margin includes allocated fixed night costs."),
 "Hourly":("Hourly profitability",["Delivered Orders","Contribution Margin","Rider Cost"],
           "Hours use IST. Fixed night costs follow the Stage 8B hourly allocation."),
 "Period":("Night and Day",["Delivered Orders","Average Order Value","Contribution Margin per Order"],
           "Night runs from 00:00 to before 04:00 IST. Exactly 04:00 is Day."),
 "Customer":("Customer behaviour",["Unique Customers","Night Customers","Night Repeat Rate"],
             "Night repeat means at least two night orders divided by night customers in scope."),
 "Delivery":("Delivery performance",["On-Time Delivery Percentage","Average Delivery Duration","Refund Rate"],
             "On time means duration at or below promise. Refund rate is refunded GMV divided by gross GMV."),
 "Experiment":("Experiment outcomes",["Assigned Users by Group","Conversion Rate","Night Orders per Assigned User"],
               "Denominators include all assigned users. Outcomes follow the selected launch period.")}
for k,pid in tips.items():
    title,ms,desc=tipdata[k]
    write(pages/pid/"page.json",{"$schema":BASE+"page/2.1.0/schema.json","name":pid,"displayName":title+" tooltip",
          "displayOption":"FitToPage","width":480,"height":280,"type":"Tooltip","visibility":"HiddenInViewMode",
          "pageBinding":{"name":"Tooltip"+pid,"type":"Tooltip"}})
    savevis(pid,textbox(uid(pid+"/text"),(12,8,456,78),title,desc))
    for i,m in enumerate(ms): savevis(pid,card(uid(pid+"/"+m),(12+i*154,94,148,170),m,m))

def addnav(pid,active,back=False):
    if back:
        nav=[("Home · Overview","PageNavigation",original[0],False),("Back","Back",None,False)]
        x=24
        for label,action,target,on in nav:
            savevis(pid,button(uid(pid+"/nav/"+label),(x,100,180,42),label,action,target,on));x+=188
        return
    x=24
    for i,label in enumerate(labels+["Back","Reset filters"]):
        action="PageNavigation" if i<6 else ("Back" if i==6 else "ClearAllSlicers")
        target=original[i] if i<6 else None
        w=180 if i<6 else 140
        savevis(pid,button(uid(pid+"/nav/"+label),(x,100,w,42),label,action,target,i==active));x+=w+4

filters=[("City","DimCity","City",205,"Dropdown"),("Date range","DimDate","Date",265,"Between"),
         ("Week","DimDate","WeekSinceLaunch",190,"Dropdown"),("Hour","DimTime","Hour",180,"Dropdown"),
         ("Night or Day","DimTime","Period",170,"Dropdown")]
inventory=[]
model=load(modelpath)
fact=next(t for t in model["model"]["tables"] if t["name"]=="FactOrders")
measures=fact["measures"]
def newmeasure(name,expr):
    measures.append({"name":name,"expression":expr,"formatString":"General","lineageTag":str(uuid.uuid5(uuid.NAMESPACE_URL,"zippto/"+name)),
                     "description":"Stage 8E display only."})
newmeasure("Interactive Scope Label",'VAR CityLabel = IF(ISFILTERED(DimCity), "Selected cities", "All cities") VAR DateLabel = IF(ISFILTERED(DimDate), " · Selected dates", " · Launch scope") RETURN CityLabel & DateLabel')
for i,n in enumerate(names):
    newmeasure("Interactive Title "+str(i+1),'"'+n+' · " & [Interactive Scope Label]')
newmeasure("Interactive Margin Color",'IF([Contribution Margin] < 0, "#FF4C4C", "#007E75")')
write(modelpath,model)

for i,pid in enumerate(original):
    p=load(pages/pid/"page.json")
    p["height"]=1052
    content=[]
    for f in (pages/pid/"visuals").glob("*/visual.json"):
        v=load(f)
        if v["position"]["y"]>=100:
            v["position"]["y"]+=152
            vt=v["visual"]["visualType"]
            if vt!="textbox":
                title=str(v["visual"].get("visualContainerObjects",{}).get("title",""))
                typ="Experiment" if i==5 else ("City" if "city" in title.lower() else
                    "Hourly" if "hour" in title.lower() or i==2 else
                    "Customer" if i==3 else "Delivery" if i==4 else "Period")
                v["visual"].setdefault("visualContainerObjects",{})["visualTooltip"]=props(
                    show=lit("true"),type=text("ReportPage"),section=text(tips[typ]))
                if vt=="lineChart":
                    v["visual"]["visualContainerObjects"]["title"]=props(show=lit("true"),
                        text={"expr":field("FactOrders","Interactive Title "+str(i+1),"Measure")},
                        fontColor=color("#0A0F1E"))
                if "margin" in title.lower() or "contribution" in title.lower():
                    if vt in ("clusteredBarChart","clusteredColumnChart"):
                        v["visual"].setdefault("objects",{})["dataPoint"]=props(defaultColor={
                            "solid":{"color":{"expr":field("FactOrders","Interactive Margin Color","Measure")}}})
                content.append(v["name"])
            write(f,v)
    addnav(pid,i)
    x=24; slicers=[]
    for label,t,c,w,mode in filters:
        v=slicer(pid,label,t,c,(x,148,w,104),mode);savevis(pid,v);slicers.append(v["name"]);x+=w+12
    if i==5:
        v=slicer(pid,"Experiment group","DimExperiment","experiment_group",(x,148,322,104))
        savevis(pid,v);slicers.append(v["name"])
    else:
        savevis(pid,textbox(uid(pid+"/scope"),(x,148,322,104),"Filter scope",
             "Dates and hours filter outcomes. Experiment group is on the Experiment page."))
    # Explicit filtering, and isolate experiment charts from each other to protect cohort comparisons.
    interactions=[]
    for s in slicers:
        for t in content: interactions.append({"source":s,"target":t,"type":"DataFilter"})
    for s in content:
        for t in content:
            if s!=t: interactions.append({"source":s,"target":t,"type":"NoFilter" if i==5 else "DataFilter"})
    p["visualInteractions"]=interactions
    write(pages/pid/"page.json",p)
    inventory.append({"page":names[i],"slicers":len(slicers),"navigation":8,"data_visuals":len(content),
                      "interaction_pairs":len(interactions)})

def drillpage(pid,name,t,c):
    filt="Filter"+uuid.uuid5(uuid.NAMESPACE_URL,pid).hex[:24]
    expr=field(t,c)
    p={"$schema":BASE+"page/2.1.0/schema.json","name":pid,"displayName":name,"displayOption":"FitToPage",
       "width":1440,"height":900,"type":"Drillthrough","visibility":"HiddenInViewMode",
       "filterConfig":{"filters":[{"name":filt,"field":expr,"type":"Categorical","howCreated":"Drillthrough"}]},
       "pageBinding":{"name":"Binding"+pid,"type":"Drillthrough","parameters":[
           {"name":"Param"+pid,"boundFilter":filt,"fieldExpr":expr}]}}
    write(pages/pid/"page.json",p)
    savevis(pid,textbox(uid(pid+"/title"),(24,12,1392,80),name,"Right-click a matching city or store data point and choose Drill through."))
    addnav(pid,0,True)
    for j,m in enumerate(["Delivered Orders","Net GMV","Contribution Margin","Contribution Margin per Order"]):
        savevis(pid,card(uid(pid+"/card/"+m),(24+j*350,160,336,100),m,m))
drillpage(citydetail,"City detail","DimCity","City")
savevis(citydetail,table(uid("city/stores"),(24,284,1392,584),[col("DimStore","store_id"),
    measure("Delivered Orders"),measure("Net GMV"),measure("Contribution Margin"),
    measure("Contribution Margin per Order"),measure("On-Time Delivery Percentage")],
    "Store performance · right-click a store for detail"))
drillpage(storedetail,"Store detail","DimStore","store_id")
savevis(storedetail,table(uid("store/weekly"),(24,284,1392,584),[col("DimDate","Date"),col("DimTime","Hour"),
    measure("Delivered Orders"),measure("Net GMV"),measure("Rider Cost"),measure("Night Store Cost"),
    measure("Contribution Margin"),measure("On-Time Delivery Percentage")],
    "Daily and hourly detail · INR"))
meta["pageOrder"]=original+[citydetail,storedetail]+list(tips.values())
write(pages/"pages.json",meta)
write(dest/"stage8e_interaction_inventory.json",{"pages":inventory,"drillthrough":{"City":citydetail,"Store":storedetail},
      "tooltip_pages":tips,"notes":"Definitions authored in PBIR; Desktop behavior unverified."})
print(f"Created {dest} with {len(meta['pageOrder'])} pages")


from display_additions import apply
apply(dest)




