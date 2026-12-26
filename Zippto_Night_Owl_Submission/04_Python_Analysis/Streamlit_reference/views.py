"""The six dashboard pages."""
import numpy as np
import pandas as pd
import streamlit as st
from charts import figure
from metrics import summarize, grouped, customer_frequency, experiment_table

def money(x):
    return "—" if pd.isna(x) else f"₹{x:,.2f}"

def percent(x):
    return "—" if pd.isna(x) else f"{100*x:.2f}%"

def plot(data,kind,x,y,color=None,title=""):
    if data.empty:
        st.info("No data for this chart with the current filters.")
    else:
        st.plotly_chart(figure(data,kind,x,y,color,title),width="stretch")

def table(data, name):
    st.dataframe(data,hide_index=True,width="stretch")
    st.download_button("Download CSV",data.to_csv(index=False).encode("utf-8-sig"),
                       file_name=name+".csv",mime="text/csv",key="download_"+name)

def kpis(f,h):
    s = summarize(f,h)
    items = [("Delivered orders",f"{s['orders']:,}"),("Gross GMV",money(s["gmv"])),
        ("Net GMV",money(s["net_gmv"])),("Average order value",money(s["aov"])),
        ("Contribution margin",money(s["margin"])),("Margin / order",money(s["margin_per_order"])),
        ("Night repeat rate",percent(s["night_repeat"])),("On-time delivery",percent(s["on_time"]))]
    for start in (0,4):
        for col,(label,value) in zip(st.columns(4),items[start:start+4]):
            col.metric(label,value)

def executive(f,h):
    st.header("Executive overview")
    kpis(f,h)
    st.caption("Gross GMV precedes refunds and discounts. Net GMV subtracts refunds. Margin follows the cost sheet.")
    p = grouped(f,h,["order_period"])
    a,b = st.columns(2)
    with a:
        plot(p,"bar","order_period","orders",title="Delivered orders by period")
    with b:
        plot(p,"bar","order_period","margin",title="Contribution by period · INR")
    st.subheader("City performance")
    table(grouped(f,h,["city"]),"executive_city")

def revenue(f,h):
    st.header("Orders and revenue")
    p = grouped(f,h,["week","order_period"])
    plot(p,"line","week","orders","order_period","Delivered orders by week")
    plot(p,"line","week","gmv","order_period","Gross GMV by week · INR")
    plot(p,"line","week","aov","order_period","Gross AOV by week · INR")
    table(p,"order_revenue_week")

def profitability(f,h):
    st.header("Profitability")
    st.caption("Revenue = cost-sheet share of sales after discounts + delivery fees. Refunds are reported separately.")
    city = grouped(f,h,["city","order_period"])
    plot(city,"bar","city","margin","order_period","Contribution by city and period · INR")
    hour = grouped(f,h,["hour"])
    plot(hour,"line","hour","margin_per_order",title="Contribution per order by IST hour")
    st.subheader("Drill into a city and hour band")
    cities = sorted(f.city.unique())
    bands = sorted(f.hour_band.unique())
    if cities and bands:
        left,right = st.columns(2)
        city_choice = left.selectbox("City drill-down",cities,key="profit_city")
        band_choice = right.selectbox("Hour-band drill-down",bands,key="profit_band")
        sub = f.loc[f.city.eq(city_choice)&f.hour_band.eq(band_choice)]
        hh = h.loc[h.city.eq(city_choice)&h.hour_band.eq(band_choice)] if not h.empty else h
        kpis(sub,hh)
        table(grouped(sub,hh,["week","hour"]),"profit_drill")
    else:
        st.info("No delivered orders for the current drill-down.")
    table(city,"profit_city")

def customers(f,h):
    st.header("Customer behaviour")
    night = f.loc[f.order_period.eq("Night")]
    freq = customer_frequency(night)
    repeat = (freq.orders.ge(2).mean() if len(freq) else np.nan)
    a,b,c = st.columns(3)
    a.metric("Night customers",f"{len(freq):,}")
    b.metric("Night repeat rate",percent(repeat))
    c.metric("Night orders / night customer",f"{freq.orders.mean():.2f}" if len(freq) else "—")
    st.caption("Repeat means at least two night orders within the current filters.")
    freq_all = customer_frequency(f)
    dist = freq_all.groupby("orders").size().rename("customers").reset_index()
    plot(dist,"bar","orders","customers",title="Order frequency among active customers")
    p = grouped(f,h,["week","order_period"])
    plot(p,"line","week","orders","order_period","Day and night orders by week")
    table(dist,"customer_frequency")

def operations(f,h):
    st.header("Delivery operations")
    s = summarize(f,h)
    a,b,c = st.columns(3)
    a.metric("On-time delivery",percent(s["on_time"]))
    b.metric("Refunded GMV",money(-s["refund"]))
    c.metric("Refund rate",percent(s["refund_rate"]))
    if f.empty:
        st.info("No delivered orders for the current filters.")
        return
    q = f.assign(on_time=f.delivered_minutes.le(f.promised_minutes)).groupby(
        ["week","order_period"]).agg(orders=("user_key","size"),on_time_rate=("on_time","mean"),
        gross_gmv=("gmv","sum"),refund=("refund","sum")).reset_index()
    q["refund_rate"] = -q.refund/q.gross_gmv.replace(0,np.nan)
    q["on_time_pct"] = q.on_time_rate*100
    q["refund_pct"] = q.refund_rate*100
    plot(q,"line","week","on_time_pct","order_period","On-time delivery · %")
    plot(q,"line","week","refund_pct","order_period","Refunded GMV / gross GMV · %")
    st.caption("Refunds follow the original order’s date, city and period.")
    table(q,"operations_week")

def experiment(f,h,users,groups,meta,full_scope):
    st.header("Experiment analysis")
    st.caption("Assigned-user denominators include customers with zero orders. Only post-launch orders are used.")
    t = experiment_table(f,h,users,groups)
    if t.empty:
        st.info("No assigned users match the selected cities and groups.")
        return
    table(t.drop(columns="week"),"experiment_groups")
    st.caption("Common fixed costs are allocated equally per assigned user for this comparison, as in Stage 5.")
    if set(t["group"])=={"control","free_delivery"}:
        z = t.set_index("group").night_orders_per_user
        lift = 100*(z["free_delivery"]/z["control"]-1) if z["control"] else np.nan
        st.metric("Night-order lift",f"{lift:.2f}%" if pd.notna(lift) else "—")
    else:
        st.info("Select both experiment groups to compare lift.")
    weeks = sorted(set(f.week) | (set(h.week) if not h.empty else set()))
    parts = []
    for week in weeks:
        a = f.loc[f.week.eq(week)]
        b = h.loc[h.week.eq(week)] if not h.empty else h
        part = experiment_table(a,b,users,groups)
        part["week"] = week
        parts.append(part)
    w = pd.concat(parts,ignore_index=True) if parts else pd.DataFrame()
    if not w.empty:
        plot(w,"line","week","night_orders_per_user","group","Night orders per assigned user")
        plot(w,"line","week","margin_per_user","group","Contribution per assigned user · INR")
        if set(groups)=={"control","free_delivery"}:
            pivot = w.pivot(index="week",columns="group",values="night_orders_per_user")
            if {"control","free_delivery"}.issubset(pivot.columns):
                lift = (100*(pivot.free_delivery/pivot.control.replace(0,np.nan)-1)).rename("lift_pct").reset_index()
                plot(lift,"line","week","lift_pct",title="Weekly night-order lift · %")
    if full_scope:
        st.subheader("Validated full-experiment statistical results")
        st.caption("Stage 5 estimates. Confidence intervals are nominal and Holm p-values cover ten primary metrics.")
        table(meta,"validated_experiment_results")
    else:
        st.caption("Filtered comparisons are descriptive. Full-experiment statistical tests do not apply to these slices.")
