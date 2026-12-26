"""Generate the Stage 7 executive report and one-page memo from validated outputs."""
from pathlib import Path
from textwrap import wrap
import json
import math
import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["pdf.fonttype"] = 42
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle
from matplotlib import font_manager
from PIL import ImageFont
import pandas as pd
from stage3_run import get_queries

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output" / "pdf"
OUT.mkdir(parents=True,exist_ok=True)
W,H = 595.28,841.89
M, RIGHT, BOTTOM = 42,553,790
NAVY, INK, MUTED = "#172A43","#25374B","#526579"
TEAL, RED, PALE, LINE = "#087E8B","#B74843","#EDF4F5","#D9E2E8"
FONTS = {"regular":"DejaVu Sans","bold":"DejaVu Sans","mono":"DejaVu Sans Mono"}
FONTFILES = {k:font_manager.findfont(font_manager.FontProperties(family=v,weight="bold" if k=="bold" else "normal"))
             for k,v in FONTS.items()}
def font(k,size):
    return ImageFont.truetype(FONTFILES[k],round(size*3))
def lines(text,width,size=10,kind="regular"):
    face = font(kind,size)
    result = []
    for para in str(text).split("\n"):
        if not para:
            result.append("")
            continue
        line = ""
        for word in para.split():
            candidate = (line+" "+word).strip()
            if line and face.getlength(candidate)/3 > width:
                result.append(line)
                line = word
            else:
                line = candidate
        result.append(line)
    return result

class Page:
    def __init__(self,num,section,title,subtitle=""):
        self.fig = plt.figure(figsize=(W/72,H/72),facecolor="white")
        self.num = num
        self.rect(0,0,W,6,TEAL)
        self.text(M,22,"ZIPPTO  /  NIGHT OWL",9,"bold",TEAL)
        self.text(RIGHT,22,section.upper(),8,"bold",MUTED,ha="right")
        self.text(M,48,title,23,"bold",NAVY)
        self.y=87
        if subtitle:
            self.par(subtitle,9,MUTED,leading=13)
        self.y += 8
    def text(self,x,y,s,size=10,kind="regular",color=INK,ha="left"):
        self.fig.text(x/W,1-y/H,str(s),fontsize=size,fontfamily=FONTS[kind],
                      fontweight="bold" if kind=="bold" else "normal",color=color,ha=ha,va="top")
    def rect(self,x,y,w,h,color):
        self.fig.add_artist(Rectangle((x/W,1-(y+h)/H),w/W,h/H,transform=self.fig.transFigure,
                                      facecolor=color,edgecolor="none",zorder=-1))
    def room(self,n):
        if self.y+n>BOTTOM:
            raise ValueError(f"Page {self.num} overflows at {self.y+n:.1f}")
    def par(self,s,size=11,color=INK,leading=17,kind="regular",gap=10):
        ls=lines(s,RIGHT-M,size,kind)
        self.room(len(ls)*leading+gap)
        for l in ls:
            self.text(M,self.y,l,size,kind,color)
            self.y += leading
        self.y += gap
    def sub(self,s):
        self.room(30)
        self.y += 4
        self.text(M,self.y,s,13,"bold",TEAL)
        self.y += 25
    def table(self,headers,rows,widths,size=9,leading=13):
        def wrapped(row,kind):
            return [lines(v,w-12,size,kind) for v,w in zip(row,widths)]
        head=wrapped(headers,"bold")
        hh=max(map(len,head))*leading+12
        self.room(hh)
        self.rect(M,self.y,sum(widths),hh,NAVY)
        x=M
        for w,ls in zip(widths,head):
            for j,l in enumerate(ls): self.text(x+6,self.y+5+j*leading,l,size,"bold","white")
            x+=w
        self.y+=hh
        for i,row in enumerate(rows):
            cells=wrapped(row,"regular")
            rh=max(map(len,cells))*leading+10
            self.room(rh)
            self.rect(M,self.y,sum(widths),rh,PALE if i%2==0 else "#FFFFFF")
            x=M
            for w,ls in zip(widths,cells):
                for j,l in enumerate(ls): self.text(x+6,self.y+4+j*leading,l,size)
                x+=w
            self.y+=rh
        self.y+=12
    def axes(self,height):
        self.room(height+14)
        # Reserve space for tick labels and axis titles inside the chart block.
        ax=self.fig.add_axes([(M+65)/W,1-(self.y+height-30)/H,
                              (RIGHT-M-78)/W,(height-38)/H])
        self.y+=height+14
        return ax
    def finish(self,pdf,standalone=None):
        self.rect(M,807,RIGHT-M,1,LINE)
        self.text(M,816,"ZIPPTO  /  ANALYTICS BRIEF",8,"bold",MUTED)
        self.text(RIGHT,816,f"{self.num:02d}" if self.num!=2 else "CFO MEMO  /  1",8,"bold",MUTED,ha="right")
        pdf.savefig(self.fig)
        if standalone:
            standalone.savefig(self.fig)
        plt.close(self.fig)

def money(n,dec=2):
    return f"₹{n:,.{dec}f}"
def pct(n):
    return f"{n:.2f}%"
def load(path):
    return pd.read_csv(ROOT/path)

water=load("stage4/revenue_waterfall.csv").set_index("order_period")
city=load("stage4/profitability_city_period.csv")
night_city=city.loc[city.order_period.eq("Night")].sort_values("margin_per_order_inr")
bands=load("stage4/profitability_hour_band.csv")
be=load("stage4/break_even.csv")
stats=load("stage5/statistical_results.csv").set_index("metric")
weekly=load("stage5/weekly_contrasts.csv")
weekarms=load("stage5/dashboard_weekly.csv")
quality=load("stage2/audit/data_quality.csv")
flow=load("stage2/audit/row_flow.csv")
balance=load("stage5/balance.csv")
random=json.loads((ROOT/"stage5/randomization.json").read_text(encoding="utf-8"))
trend=json.loads((ROOT/"stage5/novelty_tests.json").read_text(encoding="utf-8"))
night_test=json.loads((ROOT/"stage5/night_economics_test.json").read_text(encoding="utf-8"))
qresults={q:load(f"stage3/q{q:02d}.csv") for q in range(1,13)}
queries=get_queries()
N,D,A=water.loc["Night"],water.loc["Day"],water.loc["all"]
assert int(A.orders)==int(qresults[3].iloc[0].total_orders)
assert abs(A.margin_inr-N.margin_inr-D.margin_inr)<0.001
assert int(be.loc[(be.city=="ALL")&(be.scenario=="cost_sheet"),"break_even_orders"].iloc[0])==42308
assert len(queries)==12

def memo(p):
    p.par("TO  Chief Financial Officer and Executive Leadership\nFROM  Zippto Night Owl Analytics",10,MUTED,15,"bold",14)
    p.sub("Business problem")
    p.par("Assess whether midnight delivery and free delivery create enough incremental demand to cover operating costs. The launch cohort covers 28 September to 22 November 2026 IST.")
    p.sub("Recommendation")
    p.par("Continue night operations with operational modifications. Pause broad free delivery and run a targeted utilization pilot before expanding coverage.",12,NAVY,18,"bold",12)
    p.sub("Three findings")
    p.par(f"1. Night orders lost {money(-N.margin_inr)} in contribution after fixed costs, or {money(-N.margin_inr/N.orders)} per order. Day contribution was {money(D.margin_inr/D.orders)} per order.")
    p.par(f"2. Hyderabad had the lowest night contribution per order at {money(night_city.iloc[0].margin_per_order_inr)}. Bengaluru was closest to break-even at {money(night_city.iloc[-1].margin_per_order_inr)}. All four cities were negative.")
    p.par(f"3. Free delivery lifted night orders per assigned user by {stats.loc['night_orders_per_user','lift_pct']:.2f}%. Night contribution per assigned user fell {money(-night_test['night_contribution_per_user_difference'])} in an exploratory comparison.")
    p.sub("Financial and customer implications")
    p.par("Fixed night-store costs were ₹2,060,800 across 896 store-nights. At the observed variable contribution, 42,308 night orders would cover that footprint versus 29,343 observed. Night repeat was 85.72% among night customers. This indicates repeat use, with limited evidence about long-term retention.")
    p.sub("Risks and next steps")
    p.par("Test concentrated coverage and targeted fee offers. Track contribution per assigned user, conversion and on-time delivery. Protect service levels while testing rider utilization. Confirm refund accounting and store opening histories before committing capital.")

def main():
    report=OUT/"zippto_night_owl_final_report.pdf"
    memo_file=OUT/"zippto_cfo_memo.pdf"
    num=0
    def page(section,title,subtitle=""):
        nonlocal num
        num+=1
        return Page(num,section,title,subtitle)
    with PdfPages(report,metadata={"Title":"Zippto Night Owl | Final business report","Author":"Zippto Night Owl Analytics"}) as pdf, \
         PdfPages(memo_file,metadata={"Title":"Zippto Night Owl | CFO memo"}) as mp:
        p=page("Executive summary","Night Owl business report","India AI Open  /  Decision brief  /  Launch cohort: 28 Sep - 22 Nov 2026 IST")
        p.sub("Decision in brief")
        p.par("Zippto wanted to know whether midnight delivery could build repeat demand while covering the cost of keeping stores open. The analysis also tested whether free delivery improved demand and economics.",12,NAVY,18,"regular",14)
        p.sub("What the data revealed")
        p.table(["Night contribution","Night margin / order","Night repeat"],[[money(N.margin_inr),money(N.margin_inr/N.orders),pct(qresults[8].iloc[0].repeat_pct)]],
                [170,170,171],10,15)
        p.par(f"Night generated {int(N.orders):,} delivered orders and positive contribution before fixed costs. The fixed night-store calendar turned that contribution into a loss. Day orders contributed {money(D.margin_inr)}.")
        p.par("Repeat purchasing is substantial among night customers. It does not establish retention beyond the observed window or show that night service caused a habit to form.")
        p.par(f"Free delivery increased night orders per assigned user by {stats.loc['night_orders_per_user','lift_pct']:.2f}%. The lift weakened from {trend['early_lift_pct']:.2f}% in weeks 1-4 to {trend['late_lift_pct']:.2f}% in weeks 5-8. Night contribution per assigned user declined.")
        p.sub("Recommended decision")
        p.par("Continue with operational modifications and a time-boxed pilot. Concentrate demand where utilization can improve, test targeted pricing, and require a contribution and service-quality review before expanding. Pause broad free delivery.",11,NAVY,16,"bold")
        p.par("Scope: cleaned delivered orders since launch unless stated otherwise. Financial results follow the cost sheet and exclude unprovided costs and refund revenue reversals. See the methodology and sensitivity sections.",9,MUTED,13)
        p.finish(pdf)

        p=page("CFO memo","CFO decision memo")
        memo(p)
        p.finish(pdf,mp)

        p=page("Data quality","Cleaning and audit","Raw files remain unchanged. Counts in the issue table overlap; the row waterfall on the next page is exclusive.")
        rows=[]
        methods={
          "Exact duplicate rows":"Keep the first identical row.",
          "Equivalent repeated IDs after exact removal":"Compare normalized fields; prefer app, then earliest line.",
          "Conflicting IDs after alignment":"Stop for review if fields disagree. None remained.",
          "Nonstandard city labels":"Trim and map case-insensitively to four cities.",
          "UTC timestamps":"Convert legacy_pos to IST; localize app as IST.",
          "Invalid timestamps":"Parse by source with strict validation.",
          "Test rows":"Exclude after deduplication.",
          "Cancelled rows":"Exclude from delivered analysis.",
          "Refund rows":"Keep signed GMV in a linked refund table.",
          "Missing promo codes":"Retain null when no code was recorded.",
          "Missing delivery minutes":"Present on all delivered orders; retain no invented values.",
          "Unmatched customer IDs":"Exclude test customer and validate retained joins."}
        for r in quality.itertuples(index=False,name=None):
            issue,affected,_,before,after=r
            rows.append([issue,f"{affected:,}",methods[issue],f"{before:,} / {after:,}"])
        p.table(["Issue","Affected","Resolution","Before / after"],rows,[133,65,211,102],9,13)
        p.par("Before/after refers to issue counts except refunds and promo nulls, which show retained rows. Refund rows are not counted as new delivered orders.",9,MUTED,13)
        p.finish(pdf)

        p=page("Data quality","Reconciliation and controls")
        p.table(["Step","Before","Removed / routed","After"],
            [[r.step.replace("_"," "),f"{r.before:,}",f"{r.removed_or_routed:,}",f"{r.after:,}"] for r in flow.itertuples()],
            [171,100,130,110])
        p.sub("Integrity and scope")
        p.par("The cleaned fact table contains 316,981 delivered orders across all 16 weeks. The 10,005 linked refunds retain their original-order city, period and launch flag. All retained customer, store and rider references passed validation.")
        p.par("The raw test count was 917. Seventeen test rows had already been removed as duplicates, leaving 900 to exclude in the waterfall. The raw cancellation and refund counts also include rows removed earlier.")
        p.par("Dates are interpreted in Asia/Kolkata. Night is 00:00 to before 04:00; 04:00 is Day. Launch begins 28 September at 00:00. No invalid timestamps remained. Source hashes confirmed that raw files were unchanged.")
        p.sub("Cost eligibility limitation")
        p.par("The store file has night-enabled flags without opening or closing histories. The cost sheet charges enabled stores every night since launch. The calendar therefore includes all 16 enabled stores for 56 nights. No zero-order store-nights were observed, although the calendar includes them by design.")
        p.finish(pdf)

        p=page("Business questions","Answers  /  01-06","SQL references point to the executable queries in the appendix. Rounded display values retain full precision in the CSV export.")
        p.table(["Q / question","Answer","SQL"],[
            ["1  Delivered orders, all weeks",f"{int(qresults[1].iloc[0].delivered_orders):,}","Q01"],
            ["2  Net GMV by city","; ".join(f"{r.city} {money(r.net_gmv)}" for r in qresults[2].itertuples()),"Q02"],
            ["3  Night share",f"{qresults[3].iloc[0].night_pct:.2f}%","Q03"],
            ["4  Gross AOV",f"Night {money(qresults[4].set_index('order_period').loc['Night','aov_gmv'])}; Day {money(qresults[4].set_index('order_period').loc['Day','aov_gmv'])}","Q04"],
            ["5  On-time delivery",f"Night {qresults[5].set_index('order_period').loc['Night','on_time_pct']:.2f}%; Day {qresults[5].set_index('order_period').loc['Day','on_time_pct']:.2f}%","Q05"],
            ["6  Contribution / order",f"Night {money(N.margin_inr/N.orders)}; Day {money(D.margin_inr/D.orders)}","Q06"]
        ],[180,275,56],10,15)
        p.par("Questions 2-6 use orders placed since launch. AOV uses gross merchandise value. On-time delivery includes orders delivered exactly within the promise. Fixed night costs are charged to Night only.",9,MUTED,13)
        p.finish(pdf)

        p=page("Business questions","Answers  /  07-12")
        exp=qresults[12].set_index("experiment_group")
        p.table(["Q / question","Answer","SQL"],[
            ["7  Lowest city margin / night order",f"{night_city.iloc[0].city} {money(night_city.iloc[0].margin_per_order_inr)}","Q07"],
            ["8  Night repeat rate",f"{qresults[8].iloc[0].repeat_pct:.2f}%","Q08"],
            ["9  Refund rate",f"Night {qresults[9].set_index('order_period').loc['Night','refund_pct']:.2f}%; Day {qresults[9].set_index('order_period').loc['Day','refund_pct']:.2f}%","Q09"],
            ["10  Duplicate rows removed",f"{int(qresults[10].iloc[0].duplicate_rows_removed):,} total, including 1,133 exact and 2,569 equivalent-ID rows","Q10"],
            ["11  Raw UTC rows",f"{int(qresults[11].iloc[0].utc_raw_rows):,}","Q11"],
            ["12  Night orders / assigned user",f"Free {exp.loc['free_delivery','night_orders_per_user']:.4f}; control {exp.loc['control','night_orders_per_user']:.4f}; lift {exp.loc['control','lift_pct']:.2f}%","Q12"]
        ],[180,275,56],10,15)
        p.par("Refund rates use absolute refunded GMV divided by gross GMV for the original order period. The experiment denominator includes all assigned users. Duplicate and UTC counts refer to the raw audit before status exclusions.",9,MUTED,13)
        p.finish(pdf)

        p=page("Unit economics","Revenue waterfall","INR  /  Delivered launch cohort  /  Cost-sheet base case")
        fields=[("Gross GMV","gmv_inr"),("Signed refunds","refund_inr"),("Net GMV","net_gmv_inr"),
                ("Discounts","discount_inr"),("Sales after discounts, before refunds","sales_inr"),
                ("Platform share of sales","platform_inr"),("Delivery fees","fee_inr"),("Total platform revenue","revenue_inr"),
                ("Rider cost","rider_inr"),("Packaging","packaging_inr"),("Night-store cost","fixed_inr"),("Contribution","margin_inr")]
        p.table(["INR","Day","Night","All"],[[label,money(D[c],2),money(N[c],2),money(A[c],2)] for label,c in fields],
                [172,113,113,113],9,13)
        p.par("The cost sheet defines revenue as 22% × (GMV - discount) + delivery fee. Net GMV is a separate measure of merchandise value after refunds. Base revenue uses discounted delivered sales and excludes refund reversals.",9,MUTED,13)
        p.par("The rider rate is ₹58 at 00-03, ₹42 at 04-05 and 22-23, and ₹34 at 06-21. Packaging is ₹7 per order. Fixed cost is ₹2,300 per enabled store-night. Additional costs are not specified.",9,MUTED,13)
        p.finish(pdf)

        p=page("Unit economics","Where contribution is earned")
        p.sub("Night margin per order by city")
        ax=p.axes(205)
        vals=night_city.margin_per_order_inr
        ax.barh(night_city.city,vals,color=RED,height=.55)
        ax.axvline(0,color=MUTED,linewidth=.8)
        ax.set_xlim(min(vals)*1.22,3)
        for i,v in enumerate(vals): ax.text(v-1,i,f"{v:.2f}",ha="right",va="center",fontsize=9,color=INK)
        ax.set_xlabel("INR per night order",fontsize=9)
        ax.tick_params(labelsize=9)
        ax.spines[["top","right","left"]].set_visible(False)
        p.sub("Contribution by four-hour band")
        ax=p.axes(205)
        colors=[RED if v<0 else TEAL for v in bands.margin_inr]
        ax.bar(bands.hour_band,bands.margin_inr/1e6,color=colors)
        ax.axhline(0,color=MUTED,linewidth=.8)
        ax.set_ylabel("INR million",fontsize=9)
        ax.tick_params(labelsize=9)
        ax.spines[["top","right"]].set_visible(False)
        p.par("16-19 produced the highest total contribution. 12-15 had the highest contribution per order at ₹98.88. Band results reflect observed order mix and allocated costs. They do not establish the effect of shifting demand between hours.",9,MUTED,13)
        p.finish(pdf)

        p=page("Unit economics","Break-even and operating choices")
        p.par("Night contribution before fixed cost was ₹1,429,286.5704, or ₹48.7096265 per order. Fixed store cost was ₹2,060,800. Break-even volume equals fixed cost divided by average variable contribution, rounded up to a whole order.")
        p.table(["City","Night orders","Break-even","Additional"],[
            [r.city,f"{r.current_orders:,}",f"{r.break_even_orders:,}",f"{r.additional_orders:,}"]
            for r in be.loc[be.scenario.eq("cost_sheet")].itertuples()],
            [150,120,120,121])
        p.par("The aggregate target is 42,308 orders, 12,965 above observed volume. It holds the 56-night footprint, order mix, prices and variable costs constant. City targets use each city's own unit contribution.")
        p.sub("Refund sensitivity")
        p.par("A scenario reversing 22% of gross refunded GMV, with fees retained and no cost recovery, gives night contribution of −₹714,893.05 and a break-even target of 44,929 orders. Actual discount and fee reversal policies are unknown.")
        p.sub("Operational priorities")
        p.par("Test demand concentration and rider scheduling in Hyderabad and Gurugram. Bengaluru is closest to break-even per order. Validate service times and lost demand before reducing coverage. Test minimum baskets or partial fees with contribution per assigned user as a guardrail.")
        p.par("Night rider cost was ₹1,701,894 and packaging was ₹205,401. Fixed store cost was the largest night cost component. Opening-status history and unlisted costs require finance verification.",9,MUTED,13)
        p.finish(pdf)

        p=page("Experiment","Design and balance","User-level assignment  /  42,000 assigned customers  /  8 launch weeks")
        p.par(f"Free delivery had 21,098 assigned users and control had 20,902. The sample-ratio test against an assumed 50:50 split gave p = {random['srm_p']:.3f}. City distribution gave chi-square p = {random['city_p']:.3f}.")
        p.table(["Baseline measure","Control","Free delivery","Std. diff."],[
            [r.characteristic.replace("_"," "),f"{r.control_mean:,.3f}",f"{r.treatment_mean:,.3f}",f"{r.standardized_difference:.3f}"]
            for r in balance.itertuples()],[172,113,113,113],8.5,12)
        p.par("Groups were similar on observed baseline ordering and GMV. Pre-launch activity and signup tenure had small standardized differences, with unadjusted p-values 0.0017 and 0.0088. Balance cannot prove randomization.",9,MUTED,13)
        p.sub("Estimation")
        p.par("Results follow assignment and include users with zero orders. Conversion uses a two-proportion z test. User means use Welch tests. Ratios use user-level influence functions. Percentile intervals use 2,000 within-arm user bootstrap resamples.")
        p.par("The ten primary p-values receive Holm adjustment. Confidence intervals are nominal 95% intervals. Common fixed costs are allocated equally across assigned users for experiment comparisons. Shared capacity may limit extrapolation to full rollout.",9,MUTED,13)
        p.finish(pdf)

        p=page("Experiment","Treatment versus control","Difference is free delivery minus control. Confidence intervals are nominal 95% intervals.")
        names={"night_conversion":"Night conversion (%)","night_orders_per_user":"Night orders / user",
               "total_orders_per_user":"Total orders / user","repeat_purchase_rate":"Repeat rate (%)",
               "average_order_value":"AOV (INR)","gmv_per_user":"GMV / user (INR)",
               "net_revenue_per_user":"Revenue / user (INR)","contribution_per_user":"Margin / user (INR)",
               "contribution_per_order":"Margin / order (INR)","day_orders_per_user":"Day orders / user"}
        rows=[]
        for name,r in stats.loc[stats.family.eq("primary")].iterrows():
            scale=100 if r.unit=="fraction" else 1
            fmt=lambda x:f"{x*scale:,.3f}" if r.unit in ["fraction","orders/user"] else f"{x*scale:,.2f}"
            rows.append([names[name],f"{fmt(r.treatment)} / {fmt(r.control)}",
                         f"{fmt(r.difference)} [{fmt(r.difference_ci_low)}, {fmt(r.difference_ci_high)}]",
                         f"{r.p_value:.2g} / {r.holm_p:.2g}"])
        p.table(["Metric","Free / control","Difference [95% CI]","p / Holm p"],rows,[128,118,166,99],8,11)
        p.par("Night orders per user increased significantly. The conversion difference was uncertain. Total orders per user rose 3.17%, while the share of users with at least two orders showed no clear change.",9,MUTED,13)
        p.par("Overall margin per user fell ₹7.47. Its unadjusted p-value was 0.0204 and Holm p-value was 0.122. Margin per order fell ₹4.22 with a Holm p-value below 0.001. The exploratory night-only margin difference was −₹12.48 per assigned user.",9,MUTED,13)
        p.finish(pdf)

        p=page("Experiment","Lift weakened over time")
        ax=p.axes(210)
        ax.errorbar(weekly.week,weekly.lift_pct,yerr=[weekly.lift_pct-weekly.lift_ci_low,
                    weekly.lift_ci_high-weekly.lift_pct],marker="o",color=TEAL,capsize=3)
        ax.axhline(0,color=MUTED,linewidth=.8)
        ax.set(xticks=range(1,9),xlabel="Week since launch",ylabel="Night-order lift (%)")
        ax.tick_params(labelsize=9)
        ax.spines[["top","right"]].set_visible(False)
        p.par("Error bars show nominal 95% delta-method intervals. The weekly comparisons are exploratory.",9,MUTED,13)
        ax=p.axes(190)
        for arm,color,label in [("control",MUTED,"Control"),("free_delivery",TEAL,"Free delivery")]:
            b=weekarms.loc[weekarms.arm.eq(arm)]
            ax.plot(b.week,b.contribution_per_user,marker="o",color=color,label=label)
        ax.set(xticks=range(1,9),xlabel="Week since launch",ylabel="Contribution / user (INR)")
        ax.legend(fontsize=8,frameon=False)
        ax.tick_params(labelsize=9)
        ax.spines[["top","right"]].set_visible(False)
        p.par(f"Lift fell from {trend['early_lift_pct']:.2f}% in weeks 1-4 to {trend['late_lift_pct']:.2f}% in weeks 5-8. The change was {trend['late_minus_early_lift_percentage_points']:.2f} percentage points (95% CI {trend['change_ci_low']:.2f} to {trend['change_ci_high']:.2f}, p = {trend['change_p']:.2g}).")
        p.par("The decline is consistent with fading novelty. Week 8 alone showed little lift. The experiment does not establish the mechanism or persistence beyond the observed period.",9,MUTED,13)
        p.finish(pdf)

        p=page("AI judgment","How the analysis was checked")
        p.sub("Where GenAI helped")
        p.par("Codex assisted with Python profiling and cleaning, SQL query construction, statistical analysis, visualizations, dashboard code and report drafting. The work used Python, Pandas, SQLite, SciPy, Matplotlib, Plotly and Streamlit.")
        p.sub("Validation")
        p.par("SQL results were checked against independent Pandas calculations in Stage 3. Stage 4 reconciled the calendar, financial totals and break-even targets with independent checks. Stage 5 used user-level resampling and cross-checked order counts and total contribution. Stage 6 tested page navigation, filters and KPI reconciliation.")
        p.sub("A documented AI error")
        p.par("The first Stage 1 timestamp diagnostic attempted to assign converted values through a datetime-like slice. Pandas warned that the assignment was discarded. The raw since-launch diagnostic showed 188,287 rows, with a maximum of 23 November 05:03:47 IST.")
        p.par("The diagnostic was corrected by applying the source-specific offset as a vectorized timedelta before converting to IST. The corrected count was 186,895 raw rows and the maximum was 22 November 23:59:33 IST. Stage 2 then parsed UTC and local sources separately and tested the launch and 04:00 boundaries.")
        p.sub("Judgment and limits")
        p.par("The error was detected through the warning and timestamp sanity checks. No raw data was changed. AI output was treated as a draft requiring execution and reconciliation. Refund accounting, store opening histories and longer-term retention remain unverified.")
        p.finish(pdf)

        p=page("Methods and sources","Evidence and reproducibility")
        p.par("The report uses the validated local outputs listed below. SQL was executed in SQLite. Monetary SQL uses integer paise and units of ₹0.0001 for the 22% revenue calculation.")
        p.table(["Evidence","Workspace source"],[
            ["Inventory and raw profile","stage1/reports/profile.md"],
            ["Cleaning, counts and validation","stage2/audit/data_quality.csv, row_flow.csv, validation.md"],
            ["Business questions and SQL","stage3/answers.md, queries.sql, views.sql, schema.sql"],
            ["Economics and sensitivity","stage4/revenue_waterfall.csv, profitability_*.csv, break_even.csv, refund_sensitivity.csv"],
            ["Experiment and uncertainty","stage5/statistical_results.csv, balance_report.md, novelty_tests.json, weekly_contrasts.csv"],
            ["Dashboard and tests","dashboard/app.py, metrics.py, tests/"]
        ],[180,331],9,13)
        p.sub("Interpretation rules")
        p.par("Refunds follow the original purchase's city, date and period. AOV uses gross GMV. Fixed store-night costs include the full enabled-store calendar. City and hourly allocations follow Stage 4. Experiment estimates use all assigned users, including those with no orders.")
        p.par("The base margin excludes refund revenue reversals and unlisted expenses. Experimental lift describes assignment under the observed mix. Multiple comparisons and shared operational capacity limit the strength of broader conclusions.")
        p.par("Reproduce the analysis with the Stage 3, 4 and 5 runners in the workspace. The appendix contains the SQL used for all 12 business questions.",9,MUTED,13)
        p.finish(pdf)

        # Keep each query together when it fits on a page.
        p=page("SQL appendix","Business queries")
        def code_section(page_obj,label,sql):
            nonlocal p,num
            code_lines=[]
            for line in sql.splitlines():
                if not line:
                    code_lines.append("")
                else:
                    code_lines.extend(wrap(line,width=96,subsequent_indent="  ",
                                           break_long_words=False,break_on_hyphens=False))
            need=31+len(code_lines)*11+12
            if p.y+need>BOTTOM:
                p.finish(pdf)
                p=page("SQL appendix","Business queries continued")
            p.sub(label)
            p.room(len(code_lines)*11+12)
            for line in code_lines:
                p.text(M+4,p.y,line,8.1,"mono",INK)
                p.y+=11
            p.y+=12
        for q,sql in queries.items():
            code_section(p,f"Q{q:02d}",sql)
        code_section(p,"Supporting views", (ROOT/"stage3/views.sql").read_text(encoding="utf-8"))
        p.finish(pdf)
    print(report)
    print(memo_file)
    print(f"Report pages: {num}")

if __name__=="__main__":
    main()
