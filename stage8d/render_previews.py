"""Render offline data previews from aggregate source data. These are not Power BI screenshots."""
from pathlib import Path
import ast,csv,json,math
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.ticker import FuncFormatter
from matplotlib import font_manager

H=Path(__file__).resolve().parent
R=H.parent
font=Path("C:/Windows/Fonts/segoeui.ttf")
if font.exists():
    font_manager.fontManager.addfont(str(font))
    plt.rcParams["font.family"]=font_manager.FontProperties(fname=str(font)).get_name()
plt.rcParams.update({"font.size":10,"axes.spines.top":False,"axes.spines.right":False,
                     "axes.spines.left":False,"axes.spines.bottom":False})
o=pd.read_csv(R/"stage2/processed/orders.csv")
o=o.loc[o.is_since_launch].copy()
o["hour"]=o.created_at_ist.str[11:13].astype(int)
o["date"]=pd.to_datetime(o.created_at_ist.str[:10])
o["week"]=(o.date-pd.Timestamp("2026-09-28")).dt.days//7+1
f=pd.read_csv(R/"stage2/processed/refunds.csv")
f=f.loc[f.original_order_since_launch]
c=pd.read_csv(R/"stage2/processed/customers.csv")
cal=pd.read_csv(R/"stage4/store_night_calendar.csv")
wf=pd.read_csv(R/"stage4/revenue_waterfall.csv").set_index("order_period")
city=pd.read_csv(R/"stage4/profitability_city.csv").set_index("city")
cp=pd.read_csv(R/"stage4/profitability_city_period.csv").set_index(["city","order_period"])
bands=pd.read_csv(R/"stage4/profitability_hour_band.csv").set_index("hour_band")
be=pd.read_csv(R/"stage4/break_even.csv").query("city == 'ALL' and scenario == 'cost_sheet'").iloc[0]
stat=pd.read_csv(R/"stage5/statistical_results.csv").set_index("metric")
groups=pd.read_csv(R/"stage5/dashboard_groups.csv").set_index("arm")
weekly=pd.read_csv(R/"stage5/dashboard_weekly.csv")
contrasts=pd.read_csv(R/"stage5/weekly_contrasts.csv").set_index("week")
hourcost=pd.read_csv(R/"stage2/processed/cost_rider_by_hour.csv").set_index("hour").rider_cost_per_order
cost=json.loads((R/"stage2/processed/cost_sheet.json").read_text(encoding="utf-8-sig"))
total=wf.loc["all"]
night=o.loc[o.order_period.eq("Night")]
nc=night.customer_id.nunique()
rep=int(night.groupby("customer_id").size().ge(2).sum())
ontime=o.delivered_minutes.le(o.promised_minutes)
freq=o.groupby("customer_id").order_id.size()
period=o.groupby(["customer_id","order_period"]).size().unstack(fill_value=0).reindex(columns=["Day","Night"],fill_value=0)
segments=[int(((period.Night>0)&(period.Day==0)).sum()),int(((period.Day>0)&(period.Night==0)).sum()),
          int(((period.Day>0)&(period.Night>0)).sum())]
signups=o[["customer_id"]].drop_duplicates().merge(c[["customer_id","signup_date"]],on="customer_id",validate="one_to_one")
signups["month"]=signups.signup_date.str[:7]
weekly_margin=o.assign(variable=cost["gross_margin_on_goods"]*(o.gmv-o.discount)+o.delivery_fee-o.hour.map(hourcost)-cost["packaging_cost_per_order"]).groupby("week").variable.sum()
cal["week"]=(pd.to_datetime(cal.service_date)-pd.Timestamp("2026-09-28")).dt.days//7+1
weekly_margin=weekly_margin-cal.groupby("week").fixed_cost_inr.sum()
def ratio(a,b): return a/b if b else float("nan")
def pct(x): return f"{100*x:.2f}%"
def money(x): return f"₹{x:,.2f}"
def number(x): return f"{x:,.0f}"
def short(x,pos=None):
    if abs(x)>=1e6: return f"{x/1e6:.2f}m"
    if abs(x)>=1e3: return f"{x/1e3:.1f}k"
    return f"{x:.3f}" if abs(x)<1 and x!=0 else (f"{x:.1f}" if abs(x)<10 and x!=0 else f"{x:.0f}")
cards={
 "Delivered Orders":number(len(o)),"Net GMV":money(total.net_gmv_inr),
 "Average Order Value":money(o.gmv.mean()),"Contribution Margin per Order":money(total.margin_inr/len(o)),
 "Night Repeat Rate":pct(rep/nc),"On-Time Delivery Percentage":pct(ontime.mean()),
 "Night Order Share":pct(len(night)/len(o)),"Unique Customers":number(o.customer_id.nunique()),
 "Average Orders per Customer":f"{freq.mean():.2f}","Night Contribution Margin":money(wf.loc["Night","margin_inr"]),
 "Night Store Cost":money(total.fixed_inr),"Break-even Night Orders":number(be.break_even_orders),
 "Additional Night Orders to Break Even":number(be.additional_orders),"Night Customers":number(nc),
 "Average Delivery Duration":f"{o.delivered_minutes.mean():.2f} min","Refund Rate":pct(-f.gmv.sum()/o.gmv.sum()),
 "Rider Cost":money(total.rider_inr),"Treatment Assigned Users":number(groups.loc["free_delivery","assigned_users"]),
 "Control Assigned Users":number(groups.loc["control","assigned_users"]),
 "Treatment vs Control Lift":f'{stat.loc["night_orders_per_user","lift_pct"]:.2f}%',
 "Night Orders Lift CI Low":f'{stat.loc["night_orders_per_user","lift_ci_low"]:.2f}%',
 "Night Orders Lift CI High":f'{stat.loc["night_orders_per_user","lift_ci_high"]:.2f}%',
 "Night Orders Holm P":f'{stat.loc["night_orders_per_user","holm_p"]:.2e}'}
def series(index,values): return list(zip([str(x) for x in index],[float(x) for x in values]))
def grouped(frame,key,col,func="sum"):
    g=frame.groupby(key)[col]; v=getattr(g,func)(); return series(v.index,v)
def rate_by(key):
    g=o.assign(ok=ontime).groupby(key).ok.mean();return series(g.index,g)
def chart_data(title):
    if title=="Margin per order by period · INR": return series(["Day","Night"],wf.loc[["Day","Night"],"margin_inr"]/wf.loc[["Day","Night"],"orders"])
    if title=="Weekly contribution · INR": return series(weekly_margin.index,weekly_margin)
    if title=="City performance · launch scope": return None
    if title=="Orders by IST hour":
        v=o.groupby("hour").size().reindex(range(24),fill_value=0);return series(v.index,v)
    if title=="Order share by period": return series(["Day","Night"],wf.loc[["Day","Night"],"orders"]/len(o))
    if title=="Weekly delivered orders":
        v=o.groupby("week").size();return series(v.index,v)
    if title=="Gross GMV by city · INR": return series(city.index,city.gmv_inr)
    if title=="AOV by city · INR": return series(city.index,city.gmv_inr/city.orders)
    if title=="Net revenue by period · INR": return series(["Day","Night"],wf.loc[["Day","Night"],"revenue_inr"])
    if title=="Revenue to contribution · INR": return [("Revenue",total.revenue_inr),("Rider",-total.rider_inr),
        ("Packaging",-total.packaging_inr),("Fixed",-total.fixed_inr),("Margin",total.margin_inr)]
    if title=="Night margin per order by city · INR":
        v=cp.xs("Night",level="order_period").margin_per_order_inr;return series(v.index,v)
    if title=="Contribution by hour band · INR": return series(bands.index,bands.margin_inr)
    if title=="Night and Day margin · INR": return series(["Day","Night"],wf.loc[["Day","Night"],"margin_inr"])
    if title=="Customers by order frequency":
        return [("1",int(freq.eq(1).sum())),("2–3",int(freq.between(2,3).sum())),
                ("4–5",int(freq.between(4,5).sum())),("6+",int(freq.ge(6).sum()))]
    if title=="Customers by period behaviour": return list(zip(["Night only","Day only","Both"],segments))
    if title=="Active buyers by signup month":
        v=signups.groupby("month").size();return series(v.index,v)
    if title=="Night customers by city":
        v=night.groupby("city").customer_id.nunique();return series(v.index,v)
    if title=="On-time delivery by city": return rate_by("city")
    if title=="Scheduled rider cost by hour · INR": return series(hourcost.index,hourcost)
    if title=="On-time delivery by period": return rate_by("order_period")
    if title=="Refunded GMV share by city": return series(city.index,-city.refund_inr/city.gmv_inr)
    if title=="Night orders per assigned user · weekly":
        return {arm:series(g.week,g.night_orders_per_user) for arm,g in weekly.groupby("arm")}
    if title=="Weekly night-order lift": return series(contrasts.index,contrasts.lift_pct/100)
    if title=="Night conversion by assigned group": return series(["control","free_delivery"],groups.loc[["control","free_delivery"],"night_converters"]/groups.loc[["control","free_delivery"],"assigned_users"])
    if title=="Contribution per assigned user · INR": return series(["control","free_delivery"],groups.loc[["control","free_delivery"],"contribution"]/groups.loc[["control","free_delivery"],"assigned_users"])
    raise KeyError(title)

with (H/"visual_inventory.csv").open(encoding="utf-8-sig",newline="") as file: inv=list(csv.DictReader(file))
pages=list(dict.fromkeys(r["page"] for r in inv))
for pi,page in enumerate(pages,1):
    rows=[r for r in inv if r["page"]==page]
    fig=plt.figure(figsize=(14.4,9),dpi=120,facecolor="#F2F5F8")
    def rect(x,y,w,h,fill,edge="#DCE2EA"):
        ax=fig.add_axes([x/1440,1-(y+h)/900,w/1440,h/900]);ax.set_axis_off()
        ax.add_patch(FancyBboxPatch((0,0),1,1,boxstyle="round,pad=0,rounding_size=0.025",
                                    transform=ax.transAxes,facecolor=fill,edgecolor=edge,clip_on=False))
        return ax
    hdr=rect(24,16,1392,80,"#0A0F1E","#0A0F1E")
    hdr.text(.015,.63,"ZIPPTO  /  NIGHT OWL     ·     "+page,transform=hdr.transAxes,
             color="white",fontsize=20,weight="bold",va="center")
    hdr.text(.015,.24,"Launch scope · IST  |  Offline source-data preview",transform=hdr.transAxes,
             color="#C7D0DD",fontsize=10,va="center")
    for row in rows:
        x,y,w,h=ast.literal_eval(row["position"]); title=row["title"]; typ=row["type"]
        panel=rect(x,y,w,h,"white")
        if typ=="textbox":
            parts=title.split("\n",1)
            panel.text(.05,.85,parts[0],transform=panel.transAxes,color="#0A0F1E",fontsize=15,weight="bold",va="top")
            if len(parts)>1:
                import textwrap
                panel.text(.05,.69,textwrap.fill(parts[1],width=38),transform=panel.transAxes,
                           color="#334155",fontsize=12,va="top",linespacing=1.45)
            continue
        if typ=="cardVisual":
            panel.text(.05,.78,title,transform=panel.transAxes,color="#475569",fontsize=10,va="center")
            panel.text(.05,.35,cards[row["measures"]],transform=panel.transAxes,color="#0A0F1E",
                       fontsize=19,weight="bold",va="center")
            continue
        panel.text(.025,.92,title,transform=panel.transAxes,color="#0A0F1E",fontsize=11,weight="bold",va="top")
        if typ=="tableEx":
            lines=["City                 Orders         Net GMV            Margin / order"]
            for n,v in city.iterrows():
                lines.append(f"{n:15} {v.orders:>7,.0f}     {v.net_gmv_inr/1e6:>7.2f}m       {v.margin_per_order_inr:>8.2f}")
            panel.text(.025,.70,"\n".join(lines),transform=panel.transAxes,va="top",family="monospace",
                       color="#334155",fontsize=10,linespacing=1.7);continue
        data=chart_data(title)
        # Chart axes are inset beneath the title.
        left=x+55; bottom=y+h-35; aw=w-80; ah=h-82
        ax=fig.add_axes([left/1440,1-bottom/900,aw/1440,ah/900],facecolor="white")
        ax.tick_params(axis="both",labelsize=8,length=0,colors="#475569")
        ax.grid(axis="y",color="#E5EAF0",linewidth=.7,zorder=0)
        if isinstance(data,dict):
            for label,vals in data.items():
                ax.plot([int(k) for k,v in vals],[v for k,v in vals],marker="o",linewidth=1.8,label=label)
            ax.legend(fontsize=7,frameon=False,loc="best")
        else:
            labels=[a for a,b in data]; vals=[b for a,b in data]
            if typ=="lineChart":
                ax.plot(range(len(vals)),vals,color="#00A995",marker="o",linewidth=2)
                ax.set_xticks(range(len(labels)),labels,rotation=45 if len(labels)>12 else 0,ha="right" if len(labels)>12 else "center")
            elif typ=="waterfallChart":
                running=0
                for j,v in enumerate(vals):
                    if j==0 or j==len(vals)-1: bottom=0
                    else: bottom=running+min(v,0)
                    height=abs(v)
                    ax.bar(j,height,bottom=bottom,color="#00A995" if v>=0 else "#FF4C4C",zorder=3)
                    if j<len(vals)-1: running+=v
                ax.set_xticks(range(len(labels)),labels)
            else:
                ax.bar(range(len(vals)),vals,color="#FF4C4C" if "margin per order by city" in title else "#00A995",zorder=3)
                step=max(1,math.ceil(len(labels)/12))
                ax.set_xticks(range(0,len(labels),step),labels[::step],rotation=35 if len(labels)>8 else 0,
                              ha="right" if len(labels)>8 else "center")
        is_pct=any(s in title.lower() for s in ["share","on-time","conversion","lift","refunded gmv"])
        if is_pct: ax.yaxis.set_major_formatter(FuncFormatter(lambda v,p:f"{v*100:.0f}%"))
        else: ax.yaxis.set_major_formatter(FuncFormatter(short))
    fig.text(.018,.008,"OFFLINE PREVIEW  ·  Source aggregates, not a Power BI render",fontsize=8,color="#475569")
    fig.savefig(H/"previews"/f"{pi:02d}_data_preview.png",dpi=120,facecolor=fig.get_facecolor())
    plt.close(fig)
print(f"Rendered {len(pages)} offline data previews.")



