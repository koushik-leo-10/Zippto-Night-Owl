"""Author six native PBIR pages and layout previews. Run build_model.py first."""
from pathlib import Path
import csv,json,uuid,html

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
PROJECT=HERE/"project"
REPORT=PROJECT/"Zippto Night Owl.Report"
DEF=REPORT/"definition"
BASE="https://developer.microsoft.com/json-schemas/fabric/item/report/definition/"

# Remove only visual files recorded by the previous generation.
manifest=HERE/"generated_visuals.json"
if manifest.exists():
    for relative in json.loads(manifest.read_text(encoding="utf-8")):
        target=(HERE/relative).resolve()
        if not target.is_relative_to(DEF.resolve()) or target.name!="visual.json":
            raise ValueError("Invalid generated visual path")
        if target.exists(): target.unlink()
        if target.parent.exists() and not any(target.parent.iterdir()): target.parent.rmdir()

def js(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def ident(s): return uuid.uuid5(uuid.NAMESPACE_URL,"zippto-report/"+s).hex[:20]
def schema(path): return BASE+path+"/schema.json"
def lit(v): return {"expr":{"Literal":{"Value":v}}}
def txt(v): return lit("'"+v.replace("'","''")+"'")
def color(v): return {"solid":{"color":txt(v)}}
def obj(**props): return [{"properties":props}]
def fld(table,prop,kind="Column"):
    return {kind:{"Expression":{"SourceRef":{"Entity":table}},"Property":prop}}
def projection(table,prop,kind):
    return {"field":fld(table,prop,kind),"queryRef":table+"."+prop,"nativeQueryRef":prop,"active":True}
def launch_filter(key):
    name="Filter"+uuid.uuid5(uuid.NAMESPACE_URL,key).hex[:24]
    return {"filters":[{"name":name,"field":fld("DimDate","IsSinceLaunch"),
      "type":"Categorical","howCreated":"User","filter":{"Version":2,
      "From":[{"Name":"d","Entity":"DimDate","Type":0}],
      "Where":[{"Condition":{"In":{"Expressions":[{"Column":{"Expression":{"SourceRef":{"Source":"d"}},
      "Property":"IsSinceLaunch"}}],"Values":[[{"Literal":{"Value":"true"}}]]}}}]}}]}
pages=[]
def page(name,subtitle):
    p={"name":name,"subtitle":subtitle,"visuals":[]};pages.append(p);return p
def add(p,typ,title,box,category=None,measures=(),launch=False,accent="#00C4B4"):
    p["visuals"].append(dict(type=typ,title=title,box=box,category=category,
        measures=list(measures),launch=launch,accent=accent))
def cards(p,items):
    gap=12; width=(1392-gap*(len(items)-1))/len(items)
    for i,(title,measure) in enumerate(items):
        add(p,"cardVisual",title,(24+i*(width+gap),112,width,110),measures=[measure],
            accent="#FF5722" if "Margin" in title else "#007E75")
def chart(p,typ,title,box,cat,measures,launch=False,accent="#00C4B4"):
    add(p,typ,title,box,cat,measures,launch,accent)
def note(p,title,box): add(p,"textbox",title,box)
def two(p,items,top=240):
    w=690;h=(876-top-12)/2
    for i,(typ,title,cat,ms,launch,accent) in enumerate(items):
        chart(p,typ,title,(24+(i%2)*702,top+(i//2)*(h+12),w,h),cat,ms,launch,accent)

p=page("Executive Overview","Launch performance  /  Are late-night orders making or losing money?")
cards(p,[("Delivered orders","Delivered Orders"),("Net GMV · INR","Net GMV"),
 ("AOV · INR","Average Order Value"),("Margin / order · INR","Contribution Margin per Order"),
 ("Night repeat","Night Repeat Rate"),("On-time delivery","On-Time Delivery Percentage")])
chart(p,"clusteredColumnChart","Margin per order by period · INR",(24,242,440,300),("DimTime","Period"),["Contribution Margin per Order"])
chart(p,"lineChart","Weekly contribution · INR",(476,242,940,300),("DimDate","WeekSinceLaunch"),["Contribution Margin"],True)
note(p,"Launch snapshot\nNight operations lost ₹631,513 after fixed costs. Continue with a targeted utilization pilot and pause broad free delivery.",(24,558,440,318))
chart(p,"tableEx","City performance · launch scope",(476,558,940,318),("DimCity","City"),
      ["Delivered Orders","Net GMV","Contribution Margin","Contribution Margin per Order"])

p=page("Demand and Revenue","Order demand and merchandise value  /  Launch period · IST")
cards(p,[("Night order share","Night Order Share"),("Active customers","Unique Customers"),
         ("Orders / customer","Average Orders per Customer")])
grid=[(24,240,690,204),(726,240,690,204),(24,456,690,204),(726,456,690,204),
      (24,672,690,204),(726,672,690,204)]
for box,(typ,title,cat,ms,launch) in zip(grid,[
 ("clusteredColumnChart","Orders by IST hour",("DimTime","Hour"),["Delivered Orders"],False),
 ("clusteredBarChart","Order share by period",("DimTime","Period"),["Order Share by Period"],False),
 ("lineChart","Weekly delivered orders",("DimDate","WeekSinceLaunch"),["Delivered Orders"],True),
 ("clusteredBarChart","Gross GMV by city · INR",("DimCity","City"),["Gross Merchandise Value"],False),
 ("clusteredBarChart","AOV by city · INR",("DimCity","City"),["Average Order Value"],False),
 ("clusteredColumnChart","Net revenue by period · INR",("DimTime","Period"),["Net Revenue"],False)]):
    chart(p,typ,title,box,cat,ms,launch)

p=page("Unit Economics","Contribution after listed costs  /  Fixed costs include eligible empty store-nights")
cards(p,[("Night margin · INR","Night Contribution Margin"),("Fixed night cost · INR","Night Store Cost"),
         ("Break-even night orders","Break-even Night Orders"),("Additional orders","Additional Night Orders to Break Even")])
two(p,[
 ("waterfallChart","Revenue to contribution · INR",("CostBridge","Step"),["Waterfall Amount"],False,"#00C4B4"),
 ("clusteredBarChart","Night margin per order by city · INR",("DimCity","City"),["Night Margin per Order"],False,"#FF4C4C"),
 ("clusteredBarChart","Contribution by hour band · INR",("DimTime","HourBand"),["Contribution Margin"],False,"#00C4B4"),
 ("clusteredColumnChart","Night and Day margin · INR",("DimTime","Period"),["Contribution Margin"],False,"#FF5722")])

p=page("Customer Behaviour","Observed purchasing behaviour  /  Signup cohorts have unequal follow-up")
cards(p,[("Unique customers","Unique Customers"),("Night customers","Night Customers"),
         ("Night repeat","Night Repeat Rate"),("Orders / customer","Average Orders per Customer")])
two(p,[
 ("clusteredBarChart","Customers by order frequency",("FrequencyBands","Band"),["Customers in Frequency Segment"],False,"#00C4B4"),
 ("clusteredBarChart","Customers by period behaviour",("CustomerPeriodSegments","Segment"),["Customers by Period Segment"],False,"#FF5722"),
 ("lineChart","Active buyers by signup month",("DimCustomer","SignupMonth"),["Unique Customers"],False,"#00C4B4"),
 ("clusteredBarChart","Night customers by city",("DimCity","City"),["Night Customers"],False,"#00C4B4")])

p=page("Delivery Operations","Service quality and refunds  /  Refunds follow the original order")
cards(p,[("On-time delivery","On-Time Delivery Percentage"),("Delivery minutes","Average Delivery Duration"),
         ("Refund rate","Refund Rate"),("Rider cost · INR","Rider Cost")])
two(p,[
 ("clusteredBarChart","On-time delivery by city",("DimCity","City"),["On-Time Delivery Percentage"],False,"#00C4B4"),
 ("lineChart","Scheduled rider cost by hour · INR",("DimTime","Hour"),["Scheduled Rider Cost per Order"],False,"#FF5722"),
 ("clusteredColumnChart","On-time delivery by period",("DimTime","Period"),["On-Time Delivery Percentage"],False,"#00C4B4"),
 ("clusteredBarChart","Refunded GMV share by city",("DimCity","City"),["Refund Rate"],False,"#FF4C4C")])

p=page("Experiment and Growth","Assigned-user analysis  /  Full population includes users with zero orders")
cards(p,[("Treatment users","Treatment Assigned Users"),("Control users","Control Assigned Users"),
         ("Night order lift","Treatment vs Control Lift"),("Lift CI low","Night Orders Lift CI Low"),
         ("Lift CI high","Night Orders Lift CI High"),("Holm p-value","Night Orders Holm P")])
two(p,[
 ("lineChart","Night orders per assigned user · weekly",("DimDate","WeekSinceLaunch"),
     ["Treatment Night Orders per Assigned User","Control Night Orders per Assigned User"],True,"#00C4B4"),
 ("lineChart","Weekly night-order lift",("DimDate","WeekSinceLaunch"),["Treatment vs Control Lift"],True,"#FF5722"),
 ("clusteredColumnChart","Night conversion by assigned group",("DimExperiment","experiment_group"),["Conversion Rate"],False,"#00C4B4"),
 ("clusteredColumnChart","Contribution per assigned user · INR",("DimExperiment","experiment_group"),
     ["Contribution Margin per Assigned User"],False,"#FF5722")],top=270)
# Add the novelty statistic as a compact, explicitly full-sample annotation in the header.
nov=json.loads((ROOT/"stage5/novelty_tests.json").read_text(encoding="utf-8-sig"))
pages[-1]["subtitle"]=("All assigned users  /  Lift: weeks 1–4 "
    f'{nov["early_lift_pct"]:.2f}% → weeks 5–8 {nov["late_lift_pct"]:.2f}% · full-sample reference')

def text_visual(name,title,box,header=False):
    x,y,w,h=box
    if header:
        runs=[{"textRuns":[{"value":title[0],"textStyle":{"fontFamily":"Segoe UI Semibold","fontSize":"24pt","color":"#FFFFFF"}}]},
              {"textRuns":[{"value":title[1],"textStyle":{"fontFamily":"Segoe UI","fontSize":"11pt","color":"#C7D0DD"}}]}]
    else:
        parts=title.split("\n",1)
        runs=[{"textRuns":[{"value":parts[0],"textStyle":{"fontFamily":"Segoe UI Semibold","fontSize":"17pt","color":"#0A0F1E"}}]}]
        if len(parts)>1: runs.append({"textRuns":[{"value":parts[1],"textStyle":{"fontFamily":"Segoe UI","fontSize":"13pt","color":"#334155"}}]})
    visual={"visualType":"textbox","objects":{"general":obj(paragraphs=runs)}}
    if header: visual["visualContainerObjects"]={"background":obj(show=lit("true"),color=color("#0A0F1E"))}
    return {"$schema":schema("visualContainer/2.4.0"),"name":name,
        "position":{"x":x,"y":y,"width":w,"height":h,"z":1000,"tabOrder":0},"visual":visual}
def make_visual(name,spec,index):
    typ=spec["type"];x,y,w,h=spec["box"]
    if typ=="textbox": return text_visual(name,spec["title"],spec["box"])
    ms=[projection("FactOrders",m,"Measure") for m in spec["measures"]]
    query={}
    if typ=="cardVisual": query={"Data":{"projections":ms}}
    elif typ=="tableEx":
        cat=projection(*spec["category"],"Column") if spec["category"] else None
        query={"Values":{"projections":([cat] if cat else [])+ms}}
    else:
        query={"Category":{"projections":[projection(*spec["category"],"Column")]},
               "Y":{"projections":ms}}
    visual={"visualType":typ,"query":{"queryState":query},
        "visualContainerObjects":{
           "title":obj(show=lit("true"),
                       text=txt(spec["title"]),fontColor=color("#0A0F1E"),fontSize=lit("11D" if typ=="cardVisual" else "13D")),
           "background":obj(show=lit("true"),color=color("#FFFFFF"),transparency=lit("0D")),
           "border":obj(show=lit("true"),color=color("#DCE2EA"),radius=lit("8D"))},
        "drillFilterOtherVisuals":True}
    if typ=="cardVisual":
        visual["objects"]={"value":[{"properties":{"fontSize":lit("24D"),"fontColor":color("#0A0F1E")},"selector":{"id":"default"}}],
                           "label":[{"properties":{"show":lit("false"),"fontSize":lit("11D"),"color":color("#475569")},"selector":{"id":"default"}}]}
    elif typ not in ("tableEx",):
        visual["objects"]={"dataPoint":obj(defaultColor=color(spec["accent"]))}
    result={"$schema":schema("visualContainer/2.4.0"),"name":name,
       "position":{"x":round(x,2),"y":round(y,2),"width":round(w,2),"height":round(h,2),
                   "z":1000*(index+1),"tabOrder":index+1},"visual":visual}
    if spec["launch"]: result["filterConfig"]=launch_filter(name)
    return result

js(PROJECT/"Zippto Night Owl.pbip",{"version":"1.0","artifacts":[{"report":{"path":"Zippto Night Owl.Report"}}],
   "settings":{"enableAutoRecovery":True}})
js(REPORT/"definition.pbir",{"$schema":"https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json",
   "version":"4.0","datasetReference":{"byPath":{"path":"../Zippto Night Owl.SemanticModel"}}})
js(DEF/"version.json",{"$schema":schema("versionMetadata/1.0.0"),"version":"2.0.0"})
js(DEF/"report.json",{"$schema":schema("report/3.1.0"),
   "themeCollection":{"baseTheme":{"name":"CY24SU06","reportVersionAtImport":
      {"visual":"2.4.0","report":"3.1.0","page":"2.1.0"},"type":"SharedResources"}}})
ids=[ident(p["name"]) for p in pages]
js(DEF/"pages/pages.json",{"$schema":schema("pagesMetadata/1.0.0"),"pageOrder":ids,"activePageName":ids[0]})
inventory=[]
for pi,(p,pid) in enumerate(zip(pages,ids),1):
    folder=DEF/"pages"/pid
    js(folder/"page.json",{"$schema":schema("page/2.1.0"),"name":pid,"displayName":p["name"],
        "displayOption":"FitToPage","height":900,"width":1440,
        "objects":{"background":obj(color=color("#F2F5F8"),transparency=lit("0D"))}})
    header=ident(pid+"/header")
    js(folder/"visuals"/header/"visual.json",
       text_visual(header,("ZIPPTO  /  NIGHT OWL     ·     "+p["name"],p["subtitle"]),(24,16,1392,80),True))
    for j,spec in enumerate(p["visuals"],1):
        vid=ident(pid+"/"+str(j)+"/"+spec["title"])
        js(folder/"visuals"/vid/"visual.json",make_visual(vid,spec,j))
        inventory.append({"page":p["name"],"visual_id":vid,"type":spec["type"],"title":spec["title"],
           "category":".".join(spec["category"]) if spec["category"] else "",
           "measures":"; ".join(spec["measures"]),"launch_filter":spec["launch"],"position":str(spec["box"])})
    # A layout preview derived from the actual visual positions. No simulated data marks.
    esc=html.escape
    svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1440 900">',
         '<rect width="1440" height="900" fill="#F2F5F8"/>',
         '<rect x="24" y="16" width="1392" height="80" rx="10" fill="#0A0F1E"/>',
         f'<text x="44" y="50" font-family="Segoe UI,Arial" font-size="27" font-weight="bold" fill="white">{esc(p["name"])}</text>',
         f'<text x="44" y="77" font-family="Segoe UI,Arial" font-size="15" fill="#C7D0DD">{esc(p["subtitle"])}</text>']
    for spec in p["visuals"]:
        x,y,w,h=spec["box"]; label=spec["title"].split("\n")[0]
        svg += [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="white" stroke="#DCE2EA"/>',
                f'<rect x="{x+12}" y="{y+13}" width="4" height="22" rx="2" fill="{spec["accent"]}"/>',
                f'<text x="{x+24}" y="{y+30}" font-family="Segoe UI,Arial" font-size="16" font-weight="bold" fill="#0A0F1E">{esc(label)}</text>',
                f'<text x="{x+24}" y="{y+53}" font-family="Segoe UI,Arial" font-size="13" fill="#475569">{esc(spec["type"])}</text>']
        if spec["type"]!="textbox" and h>150:
            fields=", ".join(spec["measures"])
            if len(fields)>70: fields=fields[:67]+"…"
            svg.append(f'<text x="{x+24}" y="{y+77}" font-family="Segoe UI,Arial" font-size="13" fill="#475569">{esc(fields)}</text>')
    svg.append('<text x="24" y="896" font-family="Arial" font-size="11" fill="#475569">Layout preview · not a Power BI render</text></svg>')
    (HERE/"previews"/f"{pi:02d}_layout.svg").write_text("\n".join(svg),encoding="utf-8")
with (HERE/"visual_inventory.csv").open("w",encoding="utf-8-sig",newline="") as f:
    writer=csv.DictWriter(f,fieldnames=list(inventory[0]));writer.writeheader();writer.writerows(inventory)
print(f"Created {len(pages)} pages and {len(inventory)} content visuals plus page headers.")


manifest.write_text(json.dumps([p.relative_to(HERE).as_posix() for p in DEF.rglob("visual.json")],indent=2),encoding="utf-8")

