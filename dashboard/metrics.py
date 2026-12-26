"""Metric definitions shared by every dashboard page."""
import numpy as np
import pandas as pd

AMOUNTS = ["gmv","refund","net_gmv","discount","delivery_fee","revenue","variable_cost","fixed_cost"]

def divide(a,b):
    return a/b if b else np.nan

def summarize(f, h):
    n = len(f)
    values = {c:float(f[c].sum()) for c in AMOUNTS}
    values["fixed_cost"] += float(h.fixed_cost.sum()) if not h.empty else 0
    values["margin"] = values["revenue"]-values["variable_cost"]-values["fixed_cost"]
    night = f.loc[f.order_period.eq("Night")]
    frequency = night.groupby("user_key").size()
    values.update(orders=n,aov=divide(values["gmv"],n),
        margin_per_order=divide(values["margin"],n),
        night_repeat=divide(int(frequency.ge(2).sum()),len(frequency)),
        on_time=divide(int(f.delivered_minutes.le(f.promised_minutes).sum()),n),
        refund_rate=divide(-values["refund"],values["gmv"]))
    return values

def grouped(f,h,keys):
    """Aggregate amounts and order counts, retaining overhead-only groups."""
    agg = {c:"sum" for c in AMOUNTS}
    a = f.groupby(keys,observed=True).agg(**{c:(c,"sum") for c in AMOUNTS},
                                           orders=("user_key","size")).reset_index()
    if not h.empty:
        b = h.groupby(keys,observed=True).fixed_cost.sum().reset_index()
        b = b.rename(columns={"fixed_cost":"extra_fixed"})
        a = a.merge(b,on=keys,how="outer")
        a["fixed_cost"] = a.fixed_cost.fillna(0)+a.extra_fixed.fillna(0)
        a = a.drop(columns="extra_fixed").fillna(0)
    a["margin"] = a.revenue-a.variable_cost-a.fixed_cost
    a["aov"] = a.gmv/a.orders.replace(0,np.nan)
    a["margin_per_order"] = a.margin/a.orders.replace(0,np.nan)
    return a.sort_values(keys).reset_index(drop=True)

def customer_frequency(f):
    return f.groupby("user_key").size().rename("orders").reset_index()

def experiment_table(f,h,users,groups,weekly=False):
    """ITT denominators include zero-order users. Inputs contain both arms."""
    selected = users
    total_users = len(selected)
    fixed = float(f.fixed_cost.sum()) + (float(h.fixed_cost.sum()) if not h.empty else 0)
    keys = sorted(f.week.unique()) if weekly else [None]
    rows = []
    for week in keys:
        b = f.loc[f.week.eq(week)] if week is not None else f
        hh = h.loc[h.week.eq(week)] if week is not None and not h.empty else h
        cost = float(b.fixed_cost.sum())+(float(hh.fixed_cost.sum()) if not hh.empty else 0)
        for group in groups:
            n = int(selected["group"].eq(group).sum())
            if not n or not total_users:
                continue
            orders = b.loc[b["group"].eq(group)]
            night = orders.loc[orders.order_period.eq("Night")]
            margin = orders.revenue.sum()-orders.variable_cost.sum()-cost*n/total_users
            rows.append({"week":week,"group":group,"assigned_users":n,"orders":len(orders),
                "night_orders":len(night),"night_orders_per_user":len(night)/n,
                "night_conversion":night.user_key.nunique()/n,"orders_per_user":len(orders)/n,
                "gmv_per_user":orders.gmv.sum()/n,"revenue_per_user":orders.revenue.sum()/n,
                "margin_per_user":margin/n,"margin_per_order":divide(margin,len(orders))})
    return pd.DataFrame(rows)
