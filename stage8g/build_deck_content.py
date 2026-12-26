"""Build local, implementation-ready executive slide content from validated exports."""
from pathlib import Path
import json
import pandas as pd
H=Path(__file__).resolve().parent;R=H.parent
def csv(p):return pd.read_csv(R/p)
def js(p):return json.loads((R/p).read_text(encoding="utf-8-sig"))
def inr(v):return f"₹{v:,.2f}" if v>=0 else f"−₹{-v:,.2f}"
def num(v):return f"{v:,.0f}"
def pct(v):return f"{v:.2f}%"
wf=csv("stage4/revenue_waterfall.csv").set_index("order_period")
a,n,d=[wf.loc[x] for x in ["all","Night","Day"]]
cities=csv("stage4/profitability_city_period.csv").query("order_period == 'Night'").sort_values("margin_per_order_inr")
bands=csv("stage4/profitability_hour_band.csv").sort_values("hour_band")
be=csv("stage4/break_even.csv").query("city == 'ALL' and scenario == 'cost_sheet'").iloc[0]
q={i:csv(f"stage3/q{i:02}.csv") for i in range(1,13)}
st=csv("stage5/statistical_results.csv").set_index("metric")
groups=csv("stage5/dashboard_groups.csv").set_index("arm")
groups["night_orders_per_user"]=groups.night_orders/groups.assigned_users
nov=js("stage5/novelty_tests.json");ne=js("stage5/night_economics_test.json")
assert int(a.orders)==int(q[3].iloc[0].total_orders)
assert abs(a.margin_inr-n.margin_inr-d.margin_inr)<0.001
assert int(be.break_even_orders)==42308 and int(be.store_nights)==896
assert abs(a.net_gmv_inr-(a.gmv_inr+a.refund_inr))<0.01
slides=[]
def add(title,layout,copy,sources,visual=None,notes=""):
    slides.append({"number":len(slides)+1,"title":title,"layout":layout,"copy":copy,"sources":sources,
                   "visual":visual or {"type":"text"},"speaker_notes":notes})
def bars(labels,values,unit):return {"type":"bar","labels":list(labels),"values":[float(x) for x in values],"unit":unit}
add("Zippto Night Owl","Cover",
    ["Are late-night orders making or losing money?","Executive decision brief","Launch cohort · 28 Sep–22 Nov 2026 · IST"],
    ["output/pdf/zippto_night_owl_final_report.pdf"],notes="Introduce the decision. The analysis uses project exports.")
add("Night demand must cover the cost of staying open","Headline and two text columns",
    ["Night runs from 00:00 to before 04:00 IST. Day covers all other hours.",
     "Measure demand and repeat purchasing, then assess contribution after fixed night-store costs.",
     "Evaluate whether free delivery improves outcomes for assigned users."],
    ["stage7_report.py","stage8c/definitions_and_scope.md"])
add("The launch analysis covers eight weeks","Two scope panels",
    [f"{num(q[1].iloc[0].delivered_orders)} cleaned delivered orders across all 16 weeks.",
     f"{num(a.orders)} delivered orders since launch across four cities.",
     f"{num(groups.assigned_users.sum())} users assigned to the experiment."],
    ["stage3/q01.csv","stage4/revenue_waterfall.csv","stage5/dashboard_groups.csv"],
    notes="The 16-week count answers Q1. The launch window starts 28 September 2026 at 00:00 IST.")
add("Cleaning separated refunds from delivered orders","Sequential row-flow table",
    ["340,249 raw rows",
     "Removed 1,133 exact duplicates and 2,569 equivalent repeated IDs.",
     "Excluded 900 test and 8,661 cancelled rows after deduplication.",
     "Routed 10,005 refunds separately. Converted legacy_pos UTC timestamps to IST."],
    ["stage2/audit/row_flow.csv","stage2/audit/data_quality.md"],
    notes="Row flow is sequential. Raw issue counts in the quality audit can overlap.")
add("Contribution deducts costs from platform revenue","Formula and definitions",
    ["Net GMV = gross GMV less attributed refunded GMV.",
     "Platform revenue = 22% × (GMV − discounts). Net revenue adds delivery fees.",
     "Contribution = net revenue less rider, packaging and fixed night-store costs.",
     "Base revenue excludes refund revenue reversals."],
    ["stage2/processed/cost_sheet.json","stage4/revenue_waterfall.csv"],
    notes="Net GMV and net revenue are distinct. Refund reversals appear in the separate Stage 4 sensitivity.")
add("Launch GMV reached ₹97.00M","Two tables with labelled balances",
    [f"Gross GMV {inr(a.gmv_inr)}; refunded GMV {inr(-a.refund_inr)}.",
     f"Net GMV {inr(a.net_gmv_inr)}.",
     f"Platform revenue {inr(a.platform_inr)} plus fees {inr(a.fee_inr)} gives net revenue {inr(a.revenue_inr)}.",
     f"Contribution after listed costs {inr(a.margin_inr)}."],
    ["stage4/revenue_waterfall.csv"],{"type":"table","columns":["Measure","INR"],
    "rows":[["Gross GMV",float(a.gmv_inr)],["Discounts",float(a.discount_inr)],["Net sales",float(a.sales_inr)],
    ["Platform revenue",float(a.platform_inr)],["Delivery fees",float(a.fee_inr)],["Net revenue",float(a.revenue_inr)],
    ["Rider costs",float(a.rider_inr)],["Packaging",float(a.packaging_inr)],["Fixed night costs",float(a.fixed_inr)],
    ["Contribution",float(a.margin_inr)]]},
    notes="Use a table or two linked bridges. Net GMV is a separate merchandise measure and does not feed platform revenue directly.")
add("Night orders lost ₹21.52 each after fixed costs","Two-period comparison",
    [f"Night: {num(n.orders)} orders, {pct(q[3].iloc[0].night_pct)} of launch orders.",
     f"Night AOV {inr(n.gmv_inr/n.orders)} and contribution per order {inr(n.margin_inr/n.orders)}.",
     f"Day: {num(d.orders)} orders, AOV {inr(d.gmv_inr/d.orders)} and contribution per order {inr(d.margin_inr/d.orders)}.",
     f"Night contribution {inr(n.margin_inr)}."],
    ["stage4/profitability_period.csv","stage3/q03.csv"],
    bars(["Night","Day"],[n.margin_inr/n.orders,d.margin_inr/d.orders],"INR per order"))
add("Every city had negative night contribution per order","Ranked horizontal bars",
    [f"{r.city}: {inr(r.margin_per_order_inr)} per night order." for r in cities.itertuples()],
    ["stage4/profitability_city_period.csv"],bars(cities.city,cities.margin_per_order_inr,"INR per night order"),
    "Each city incurred ₹515,200 fixed cost in the observed footprint. Hyderabad had the lowest margin per order.")
add("Fixed night costs exceed variable contribution","Cost bridge and break-even callout",
    [f"Night net revenue {inr(n.revenue_inr)} less rider {inr(n.rider_inr)} and packaging {inr(n.packaging_inr)}.",
     f"Variable contribution {inr((n.revenue_inr-n.rider_inr-n.packaging_inr))} less fixed cost {inr(n.fixed_inr)}.",
     f"Break-even {num(be.break_even_orders)} night orders versus {num(n.orders)} observed.",
     f"Highest contribution per order by four-hour band was {inr(bands.loc[bands.margin_per_order_inr.idxmax(),'margin_per_order_inr'])} at 12:00–15:59."],
    ["stage4/revenue_waterfall.csv","stage4/break_even.csv","stage4/profitability_hour_band.csv"],
    {"type":"bar","labels":bands.hour_band.tolist(),"values":bands.margin_per_order_inr.tolist(),"unit":"INR per order"},
    "Break-even holds observed variable contribution per order and fixed footprint constant. It is a sensitivity, not a forecast.")
add("Most night customers ordered at night more than once","Large percentage and denominator",
    [f"{num(q[8].iloc[0].repeat_customers)} of {num(q[8].iloc[0].night_customers)} night customers repeated.",
     f"Night repeat rate {pct(q[8].iloc[0].repeat_pct)}.",
     "Observed repeat purchasing does not establish long-term retention or causality."],
    ["stage3/q08.csv"],notes="Repeat means at least two night orders during the observed launch period.")
op=q[5].set_index("order_period");rf=q[9].set_index("order_period")
add("Night delivery was more often on time, with a higher refund share","Two paired comparisons",
    [f"On time: Night {pct(op.loc['Night','on_time_pct'])}, Day {pct(op.loc['Day','on_time_pct'])}.",
     f"Refunded GMV share: Night {pct(rf.loc['Night','refund_pct'])}, Day {pct(rf.loc['Day','refund_pct'])}.",
     "On time means delivered duration at or below the promise. Refunds follow the original order."],
    ["stage3/q05.csv","stage3/q09.csv"],{"type":"paired_panels","labels":["On time","Refunded GMV share"],
      "series":{"Night":[float(op.loc["Night","on_time_pct"]),float(rf.loc["Night","refund_pct"])],
                "Day":[float(op.loc["Day","on_time_pct"]),float(rf.loc["Day","refund_pct"])]},"unit":"percent"},
    "Use separate panels with clearly named denominators.")
night=st.loc["night_orders_per_user"];conv=st.loc["night_conversion"]
add("Free delivery increased night orders per assigned user","Two bars and confidence interval",
    [f"Treatment {groups.loc['free_delivery','night_orders_per_user']:.3f} vs control {groups.loc['control','night_orders_per_user']:.3f} night orders per assigned user.",
     f"Lift {pct(night.lift_pct)} with 95% bootstrap CI {pct(night.lift_ci_low)}–{pct(night.lift_ci_high)}. Holm p {night.holm_p:.2g}.",
     f"{num(groups.loc['free_delivery','assigned_users'])} treatment and {num(groups.loc['control','assigned_users'])} control users. Include users with zero orders.",
     f"Night conversion difference {conv.difference*100:.2f} percentage points, unadjusted p {conv.p_value:.3f}."],
    ["stage5/dashboard_groups.csv","stage5/statistical_results.csv"],
    bars(["Free delivery","Control"],[groups.loc["free_delivery","night_orders_per_user"],groups.loc["control","night_orders_per_user"]],"night orders per assigned user"),
    "Assignment is randomized at user level. The conversion difference was not statistically significant.")
cm=st.loc["contribution_per_user"]
add("Demand lift declined and profitability remains a concern","Early/late comparison and margin callout",
    [f"Night-order lift was {pct(nov['early_lift_pct'])} in weeks 1–4 and {pct(nov['late_lift_pct'])} in weeks 5–8.",
     f"Change {nov['late_minus_early_lift_percentage_points']:.2f} percentage points, 95% CI {nov['change_ci_low']:.2f} to {nov['change_ci_high']:.2f}.",
     f"Total contribution per assigned user differed by {inr(cm.difference)}. Unadjusted 95% CI {inr(cm.difference_ci_low)} to {inr(cm.difference_ci_high)}. Holm p {cm.holm_p:.3f}.",
     f"Exploratory night contribution difference {inr(ne['night_contribution_per_user_difference'])} per assigned user."],
    ["stage5/novelty_tests.json","stage5/statistical_results.csv","stage5/night_economics_test.json"],
    bars(["Weeks 1–4","Weeks 5–8"],[nov["early_lift_pct"],nov["late_lift_pct"]],"relative lift, percent"),
    "The decline is consistent with a diminishing effect. It does not establish a novelty mechanism. The total contribution result does not pass Holm adjustment at 0.05.")
add("Continue night operations with changes and pause broad free delivery","Decision and pilot plan",
    ["Test concentrated night coverage and rider utilization using city-level economics.",
     "Trial targeted fee offers with contribution per assigned user as a guardrail.",
     "Monitor on-time delivery and refunded GMV. Recalculate break-even for the pilot footprint."],
    ["output/pdf/zippto_cfo_memo.pdf","stage4/break_even.csv","stage5/statistical_results.csv"],
    notes="This is a proposed pilot, not a forecast of the effect of operational changes.")
add("The decision depends on cost and experiment assumptions","Risk register",
    ["Historical store activation and closure dates are unavailable. The cost calendar assumes enabled stores operate each launch night.",
     "Base platform revenue excludes refund reversals. Review the Stage 4 refund sensitivity before committing capital.",
     "Experiment findings apply to assigned users. Longer-term retention and the reason for declining lift remain uncertain.",
     "Power BI Desktop verification, refresh and DAX execution remain pending. No PBIX exists."],
    ["stage8b/store_night_cost.md","stage4/break_even.csv","stage5/novelty_tests.json","stage8f/known_issues.md"])
add("Decision requested: approve a targeted utilization pilot","Closing decision with appendix references",
    ["Approve a limited pilot with contribution and service guardrails.",
     "Review city economics and customer outcomes before expanding coverage.",
     "Appendix references: Stage 3 business questions, Stage 4 unit economics, Stage 5 experiment and Stage 7 CFO memo."],
    ["output/pdf/zippto_cfo_memo.pdf","output/pdf/zippto_night_owl_final_report.pdf"],
    notes="All figures come from local analytical exports. No Power BI screenshots are included.")
(H/"slide_outline.json").write_text(json.dumps(slides,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# Canva executive presentation content","",
       "Implementation-ready copy for 16 slides. Use 16:9 format and the design tokens in figma/design_spec.md. Figures are source-analysis results rounded for display. No Power BI screenshots are included.",""]
for s in slides:
    lines += [f"## {s['number']:02d}  {s['title']}","",f"Layout  {s['layout']}",""]
    lines += ["- "+x for x in s["copy"]]
    lines += ["", "Sources  "+", ".join(s["sources"]), "", "Presenter note  "+s["speaker_notes"],""]
    if s["visual"]["type"]!="text":
        lines += ["Visual data","",json.dumps(s["visual"],ensure_ascii=False,indent=2),""]
(H/"canva_slide_content.md").write_text("\n".join(lines),encoding="utf-8")
print(f"Prepared {len(slides)} slides with source references.")


