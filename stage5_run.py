"""User-level ITT experiment analysis for Zippto Night Owl."""
from pathlib import Path
import json
import math
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "stage2" / "processed"
OUT = ROOT / "stage5"
OUT.mkdir(exist_ok=True)
LAUNCH = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")
SEED, BOOTSTRAPS = 20261225, 2000
ARMS = ["control","free_delivery"]
METRICS = [
    ("night_conversion","night_active","one","fraction","proportion"),
    ("night_orders_per_user","night_orders","one","orders/user","mean"),
    ("total_orders_per_user","orders","one","orders/user","mean"),
    ("repeat_purchase_rate","repeat_active","one","fraction","mean"),
    ("average_order_value","gmv","orders","INR/order","ratio"),
    ("gmv_per_user","gmv","one","INR/user","mean"),
    ("net_revenue_per_user","revenue","one","INR/user","mean"),
    ("contribution_per_user","margin","one","INR/user","mean"),
    ("contribution_per_order","margin","orders","INR/order","ratio"),
    ("day_orders_per_user","day_orders","one","orders/user","mean"),
    ("orders_per_active_purchaser","orders","active","orders/active user","ratio"),
]

def holm(p):
    p = np.asarray(p,dtype=float)
    order = np.argsort(p)
    adjusted = np.minimum(1,np.maximum.accumulate(p[order]*(len(p)-np.arange(len(p)))))
    result = np.empty_like(p)
    result[order] = adjusted
    return result

def load_data():
    assignment = pd.read_csv(DATA/"experiment_assignment.csv")
    a = assignment.merge(pd.read_csv(DATA/"customers.csv"),on="customer_id",validate="one_to_one")
    assert len(a)==len(assignment)
    assert a.customer_id.is_unique and set(a.experiment_group)==set(ARMS)
    assert pd.to_datetime(a.assigned_at).eq(pd.Timestamp("2026-09-28")).all()
    assert pd.to_datetime(a.signup_date).lt(pd.Timestamp("2026-09-28")).all()
    a = a.set_index("customer_id").sort_index()
    o = pd.read_csv(DATA/"orders.csv")
    assert o.order_id.is_unique and o.customer_id.isin(a.index).all()
    o["time"] = pd.to_datetime(o.created_at_ist,utc=True).dt.tz_convert("Asia/Kolkata")
    assert o.time.ge(LAUNCH).eq(o.is_since_launch).all()
    assert o.time.dt.hour.lt(4).eq(o.order_period.eq("Night")).all()
    cost = json.loads((DATA/"cost_sheet.json").read_text(encoding="utf-8"))
    rider = pd.read_csv(DATA/"cost_rider_by_hour.csv").set_index("hour").rider_cost_per_order
    o["revenue"] = cost["gross_margin_on_goods"]*(o.gmv-o.discount)+o.delivery_fee
    o["variable_margin"] = o.revenue-o.time.dt.hour.map(rider)-cost["packaging_cost_per_order"]
    assert o.variable_margin.notna().all()
    post = o.loc[o.time.ge(LAUNCH)].copy()
    post["week"] = ((post.time.dt.normalize()-LAUNCH).dt.days//7+1).astype(int)
    assert set(post.week)==set(range(1,9))
    calendar = pd.read_csv(ROOT/"stage4"/"store_night_calendar.csv")
    fixed_by_week = calendar.assign(week=((pd.to_datetime(calendar.service_date)-
        pd.Timestamp("2026-09-28")).dt.days//7+1)).groupby("week").fixed_cost_inr.sum()
    assert calendar.duplicated(["store_id","service_date"]).sum()==0
    assert math.isclose(fixed_by_week.sum(),calendar.fixed_cost_inr.sum())
    return a,o,post,fixed_by_week,cost

def user_data(a,post,fixed):
    g = post.groupby("customer_id")
    u = pd.DataFrame(index=a.index)
    u["arm"] = a.experiment_group
    u["orders"] = g.size().reindex(a.index,fill_value=0)
    u["night_orders"] = post.loc[post.order_period.eq("Night")].groupby("customer_id").size().reindex(a.index,fill_value=0)
    u["day_orders"] = u.orders-u.night_orders
    u["active"] = u.orders.gt(0).astype(int)
    u["repeat_active"] = u.orders.ge(2).astype(int)
    u["night_active"] = u.night_orders.gt(0).astype(int)
    for col in ["gmv","revenue","variable_margin"]:
        u[col] = g[col].sum().reindex(a.index,fill_value=0)
    # Common footprint cost is charged equally to all assigned users.
    u["margin"] = u.variable_margin-fixed.sum()/len(a)
    night_var = post.loc[post.order_period.eq("Night")].groupby("customer_id").variable_margin.sum()
    u["night_margin"] = night_var.reindex(a.index,fill_value=0)-fixed.sum()/len(a)
    u["one"] = 1.0
    return u

def economics_diagnostics(u,post):
    rows = []
    p = post.assign(arm=post.customer_id.map(u.arm))
    for arm in ARMS:
        b = u.loc[u.arm.eq(arm)]
        n = p.loc[p.arm.eq(arm)&p.order_period.eq("Night")]
        rows.append({"arm":arm,"assigned_users":len(b),"orders":int(b.orders.sum()),
            "night_orders":int(b.night_orders.sum()),"night_converters":int(b.night_active.sum()),
            "repeat_purchasers":int(b.repeat_active.sum()),"gross_gmv":b.gmv.sum(),
            "revenue":b.revenue.sum(),"contribution":b.margin.sum(),
            "night_contribution":b.night_margin.sum(),"night_fee_mean":n.delivery_fee.mean(),
            "night_zero_fee_share":n.delivery_fee.eq(0).mean()})
    t,c = (u.loc[u.arm.eq(arm),"night_margin"].to_numpy() for arm in ["free_delivery","control"])
    diff = t.mean()-c.mean()
    se,df,p = welch_difference(diff,t-t.mean(),c-c.mean())
    crit = stats.t.ppf(.975,df)
    return pd.DataFrame(rows),{"night_contribution_per_user_difference":diff,
        "ci_low":diff-crit*se,"ci_high":diff+crit*se,"p_value":p,
        "note":"Exploratory, unadjusted Welch test; shared fixed cost allocated equally per assigned user."}

def balance(a,o):
    pre = o.loc[o.time.lt(LAUNCH)]
    b = a[["experiment_group","city"]].copy()
    b["pre_orders"] = pre.groupby("customer_id").size().reindex(a.index,fill_value=0)
    b["pre_gmv"] = pre.groupby("customer_id").gmv.sum().reindex(a.index,fill_value=0)
    b["pre_night_orders"] = pre.loc[pre.order_period.eq("Night")].groupby("customer_id").size().reindex(a.index,fill_value=0)
    b["pre_active"] = b.pre_orders.gt(0).astype(int)
    b["signup_tenure_days"] = (pd.Timestamp("2026-09-28")-pd.to_datetime(a.signup_date)).dt.days
    for city in sorted(b.city.unique()):
        b["city_"+city] = b.city.eq(city).astype(int)
    rows = []
    for col in [c for c in b if c not in ["experiment_group","city"]]:
        x = b.loc[b.experiment_group.eq("free_delivery"),col].astype(float)
        y = b.loc[b.experiment_group.eq("control"),col].astype(float)
        sd = math.sqrt((x.var()+y.var())/2)
        p_value = float(stats.ttest_ind(x,y,equal_var=False).pvalue) if sd else float("nan")
        rows.append({"characteristic":col,"treatment_mean":x.mean(),"control_mean":y.mean(),
                     "difference":x.mean()-y.mean(),"standardized_difference":(x.mean()-y.mean())/sd if sd else 0,
                     "welch_p":p_value})
    counts = pd.crosstab(b.city,b.experiment_group).reindex(columns=ARMS)
    city_test = stats.chi2_contingency(counts)
    counts["control_share"] = counts.control/counts.control.sum()
    counts["treatment_share"] = counts.free_delivery/counts.free_delivery.sum()
    n = a.experiment_group.value_counts()
    srm = stats.chisquare([n["control"],n["free_delivery"]])
    return pd.DataFrame(rows),counts.reset_index(),{"city_chi2":float(city_test.statistic),
        "city_p":float(city_test.pvalue),"srm_chi2":float(srm.statistic),"srm_p":float(srm.pvalue),
        "assigned":{k:int(v) for k,v in n.items()}}

def bootstrap_means(u,cols):
    rng = np.random.default_rng(SEED)
    result = {}
    for arm in ARMS:
        arr = u.loc[u.arm.eq(arm),cols].to_numpy(dtype=float)
        samples = []
        for start in range(0,BOOTSTRAPS,8):
            size = min(8,BOOTSTRAPS-start)
            idx = rng.integers(0,len(arr),size=(size,len(arr)))
            samples.append(arr[idx].mean(axis=1))
        result[arm] = pd.DataFrame(np.vstack(samples),columns=cols)
    return result

def ratio_influence(frame,num,den):
    x,y = frame[num].to_numpy(float),frame[den].to_numpy(float)
    value = x.mean()/y.mean()
    return value,(x-value*y)/y.mean()

def welch_difference(diff, influence_t, influence_c):
    vt = np.var(influence_t,ddof=1)/len(influence_t)
    vc = np.var(influence_c,ddof=1)/len(influence_c)
    se = math.sqrt(vt+vc)
    df = (vt+vc)**2/(vt**2/(len(influence_t)-1)+vc**2/(len(influence_c)-1)) if se else math.inf
    p = 2*stats.t.sf(abs(diff/se),df) if se else float(diff==0)
    return se,df,p

def outcomes(u):
    cols = sorted({v for _,x,y,_,_ in METRICS for v in (x,y)})
    boot = bootstrap_means(u,cols)
    t,c = (u.loc[u.arm.eq(arm)] for arm in ["free_delivery","control"])
    rows = []
    for name,num,den,unit,kind in METRICS:
        tv,ti = ratio_influence(t,num,den)
        cv,ci = ratio_influence(c,num,den)
        diff = tv-cv
        se,df,p = welch_difference(diff,ti,ci)
        bt = boot["free_delivery"][num]/boot["free_delivery"][den]
        bc = boot["control"][num]/boot["control"][den]
        if kind=="proportion":
            # Pooled two-proportion z test and unpooled normal difference interval.
            pooled = (t[num].sum()+c[num].sum())/(len(t)+len(c))
            zse = math.sqrt(pooled*(1-pooled)*(1/len(t)+1/len(c)))
            p = 2*stats.norm.sf(abs(diff/zse)) if zse else float(diff==0)
            lo,hi = diff-stats.norm.ppf(.975)*se,diff+stats.norm.ppf(.975)*se
            method = "two-proportion z; unpooled normal CI"
        else:
            lo,hi = np.quantile(bt-bc,[.025,.975])
            method = "Welch influence-function p; user bootstrap CI" if kind=="ratio" else "Welch p; user bootstrap CI"
        if cv!=0 and np.all(np.abs(bc)>1e-12) and np.all(np.sign(bc)==np.sign(cv)):
            lift = 100*diff/abs(cv)
            lift_lo,lift_hi = np.quantile(100*(bt-bc)/bc.abs(),[.025,.975])
        else:
            lift=lift_lo=lift_hi=float("nan")
        rows.append({"metric":name,"unit":unit,"treatment":tv,"control":cv,"difference":diff,
            "difference_ci_low":lo,"difference_ci_high":hi,"lift_pct":lift,"lift_ci_low":lift_lo,
            "lift_ci_high":lift_hi,"p_value":p,"test":method})
    result = pd.DataFrame(rows)
    result["holm_p"] = np.nan
    result.loc[:9,"holm_p"] = holm(result.loc[:9,"p_value"])
    result["significant_holm_05"] = pd.Series(result.holm_p.lt(.05),dtype="boolean")
    result.loc[10:,"significant_holm_05"] = pd.NA
    result["family"] = ["primary"]*10+["supplementary"]
    return result

def weekly(a,post,fixed):
    idx = a.index
    rows = []
    user_weeks = {}
    for week in range(1,9):
        b = post.loc[post.week.eq(week)]
        n = b.loc[b.order_period.eq("Night")].groupby("customer_id").size().reindex(idx,fill_value=0)
        var = b.groupby("customer_id").variable_margin.sum().reindex(idx,fill_value=0)
        night_var = b.loc[b.order_period.eq("Night")].groupby("customer_id").variable_margin.sum().reindex(idx,fill_value=0)
        user_weeks[week] = n
        for arm in ARMS:
            mask = a.experiment_group.eq(arm)
            nn,mm = n[mask],var[mask]-fixed.loc[week]/len(a)
            k, size = int(nn.gt(0).sum()), len(nn)
            z = stats.norm.ppf(.975)
            phat = k/size
            center = (phat+z*z/(2*size))/(1+z*z/size)
            half = z*math.sqrt(phat*(1-phat)/size+z*z/(4*size**2))/(1+z*z/size)
            rows.append({"week":week,"arm":arm,"assigned_users":int(mask.sum()),"night_orders":int(nn.sum()),
                "night_orders_per_user":nn.mean(),"night_converters":int(nn.gt(0).sum()),
                "night_conversion":nn.gt(0).mean(),"contribution_per_user":mm.mean(),
                "night_contribution_per_user":(night_var[mask]-fixed.loc[week]/len(a)).mean(),
                "conversion_ci_low":center-half,"conversion_ci_high":center+half,
                "orders_se":nn.std(ddof=1)/math.sqrt(len(nn)),
                "margin_se":mm.std(ddof=1)/math.sqrt(len(mm))})
    w = pd.DataFrame(rows)
    contrasts = []
    for week in range(1,9):
        t,c = (w.loc[w.week.eq(week)&w.arm.eq(arm)].iloc[0] for arm in ["free_delivery","control"])
        diff = t.night_orders_per_user-c.night_orders_per_user
        se = math.sqrt(t.orders_se**2+c.orders_se**2)
        pooled = (t.night_converters+c.night_converters)/(t.assigned_users+c.assigned_users)
        cp = t.night_conversion-c.night_conversion
        cse = math.sqrt(pooled*(1-pooled)*(1/t.assigned_users+1/c.assigned_users))
        unpooled = math.sqrt(t.night_conversion*(1-t.night_conversion)/t.assigned_users+
                             c.night_conversion*(1-c.night_conversion)/c.assigned_users)
        lift_se = 100*math.sqrt(t.orders_se**2/c.night_orders_per_user**2 +
                    t.night_orders_per_user**2*c.orders_se**2/c.night_orders_per_user**4)
        contrasts.append({"week":week,"night_order_difference":diff,"difference_ci_low":diff-1.96*se,
            "difference_ci_high":diff+1.96*se,"lift_pct":100*diff/c.night_orders_per_user,
            "lift_ci_low":100*diff/c.night_orders_per_user-1.96*lift_se,
            "lift_ci_high":100*diff/c.night_orders_per_user+1.96*lift_se,
            "night_order_p":2*stats.norm.sf(abs(diff/se)),"conversion_difference":cp,
            "conversion_diff_ci_low":cp-1.96*unpooled,"conversion_diff_ci_high":cp+1.96*unpooled,
            "conversion_p":2*stats.norm.sf(abs(cp/cse))})
    contrast = pd.DataFrame(contrasts)
    contrast["night_order_holm_p"] = holm(contrast.night_order_p)
    # User-level slope preserves within-user dependence across weeks.
    matrix = pd.DataFrame(user_weeks,index=idx)
    centered = np.arange(1,9)-4.5
    slope = matrix.to_numpy() @ centered / (centered @ centered)
    tmask = a.experiment_group.eq("free_delivery").to_numpy()
    t,c = slope[tmask],slope[~tmask]
    diff = t.mean()-c.mean()
    se,df,p = welch_difference(diff,t-t.mean(),c-c.mean())
    crit = stats.t.ppf(.975,df)
    # Compare relative lift in weeks 5–8 with weeks 1–4 using paired user influences.
    early = matrix.iloc[:,:4].sum(axis=1).to_numpy()
    late = matrix.iloc[:,4:].sum(axis=1).to_numpy()
    et,ec,lt,lc = early[tmask].mean(),early[~tmask].mean(),late[tmask].mean(),late[~tmask].mean()
    change = 100*(lt/lc-et/ec)
    it = 100*((late[tmask]-lt)/lc-(early[tmask]-et)/ec)
    ic = 100*(-lt*(late[~tmask]-lc)/lc**2+et*(early[~tmask]-ec)/ec**2)
    se2,df2,p2 = welch_difference(change,it,ic)
    crit2 = stats.t.ppf(.975,df2)
    late_t,late_c = late[tmask],late[~tmask]
    late_diff = lt-lc
    late_se,late_df,late_p = welch_difference(late_diff,late_t-lt,late_c-lc)
    late_crit = stats.t.ppf(.975,late_df)
    lift_se = 100*math.sqrt(late_t.var(ddof=1)/len(late_t)/lc**2 +
        lt**2*late_c.var(ddof=1)/len(late_c)/lc**4)
    trend = {"slope_difference_orders_per_user_per_week":diff,"slope_ci_low":diff-crit*se,
        "slope_ci_high":diff+crit*se,"slope_p":p,
        "early_lift_pct":100*(et/ec-1),"late_lift_pct":100*(lt/lc-1),
        "late_minus_early_lift_percentage_points":change,"change_ci_low":change-crit2*se2,
        "change_ci_high":change+crit2*se2,"change_p":p2,
        "late_order_difference":late_diff,"late_difference_ci_low":late_diff-late_crit*late_se,
        "late_difference_ci_high":late_diff+late_crit*late_se,"late_difference_p":late_p,
        "late_lift_ci_low":100*(lt/lc-1)-1.96*lift_se,"late_lift_ci_high":100*(lt/lc-1)+1.96*lift_se}
    return w,contrast,trend

def charts(w,contrast):
    fig,axes = plt.subplots(2,2,figsize=(11,8),constrained_layout=True)
    for arm in ARMS:
        b = w.loc[w.arm.eq(arm)]
        label = "Free delivery" if arm=="free_delivery" else "Control"
        axes[0,0].errorbar(b.week,b.night_orders_per_user,yerr=1.96*b.orders_se,marker="o",label=label)
        axes[0,1].errorbar(b.week,100*b.night_conversion,
            yerr=[100*(b.night_conversion-b.conversion_ci_low),100*(b.conversion_ci_high-b.night_conversion)],
            marker="o",label=label)
        axes[1,1].errorbar(b.week,b.contribution_per_user,yerr=1.96*b.margin_se,marker="o",label=label)
    axes[1,0].errorbar(contrast.week,contrast.lift_pct,
        yerr=[contrast.lift_pct-contrast.lift_ci_low,contrast.lift_ci_high-contrast.lift_pct],
        marker="o",color="purple")
    axes[1,0].axhline(0,color="gray",linewidth=1)
    for ax,title,y in zip(axes.flat,["Night orders per user","Night conversion","Night-order lift","Contribution per user"],
                           ["Orders/user","%","% lift","INR/user"]):
        ax.set(title=title,xlabel="Week since launch",ylabel=y,xticks=range(1,9))
        ax.grid(alpha=.25)
    axes[0,0].legend()
    fig.savefig(OUT/"weekly_novelty.png",dpi=160)
    plt.close(fig)

def main():
    a,o,post,fixed,cost = load_data()
    u = user_data(a,post,fixed)
    bal,city,randomization = balance(a,o)
    result = outcomes(u)
    economics,night_economics = economics_diagnostics(u,post)
    w,contrast,trend = weekly(a,post,fixed)
    assert u.orders.sum()==len(post) and u.night_orders.sum()==29343
    assert math.isclose(u.margin.sum(),post.variable_margin.sum()-fixed.sum(),abs_tol=1e-6)
    stage4 = pd.read_csv(ROOT/"stage4"/"profitability_total.csv").iloc[0]
    assert math.isclose(u.margin.sum(),stage4.margin_inr,abs_tol=1e-5)
    assert math.isclose((w.contribution_per_user*w.assigned_users).sum(),u.margin.sum(),abs_tol=1e-5)
    stage3 = pd.read_csv(ROOT/"stage3"/"q12.csv").set_index("experiment_group")
    for arm in ARMS:
        assert u.loc[u.arm.eq(arm),"night_orders"].sum()==stage3.loc[arm,"night_orders"]
    bal.to_csv(OUT/"balance.csv",index=False)
    city.to_csv(OUT/"city_balance.csv",index=False)
    result.to_csv(OUT/"statistical_results.csv",index=False)
    economics.to_csv(OUT/"dashboard_groups.csv",index=False)
    (OUT/"night_economics_test.json").write_text(json.dumps(night_economics,indent=2),encoding="utf-8")
    w.to_csv(OUT/"dashboard_weekly.csv",index=False)
    contrast.to_csv(OUT/"weekly_contrasts.csv",index=False)
    (OUT/"randomization.json").write_text(json.dumps(randomization,indent=2),encoding="utf-8")
    (OUT/"novelty_tests.json").write_text(json.dumps(trend,indent=2),encoding="utf-8")
    # Long format confidence-interval table for dashboard and reporting use.
    result[["metric","unit","difference","difference_ci_low","difference_ci_high",
            "lift_pct","lift_ci_low","lift_ci_high"]].to_csv(OUT/"confidence_intervals.csv",index=False)
    charts(w,contrast)
    print(json.dumps(randomization,indent=2))
    print(result.to_string(index=False))
    print(json.dumps(trend,indent=2))

if __name__ == "__main__":
    main()
