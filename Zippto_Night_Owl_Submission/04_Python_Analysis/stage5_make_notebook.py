"""Execute the experiment workflow and save an nbformat 4 notebook."""
from pathlib import Path
from contextlib import redirect_stdout
import io
import json
import os
import pandas as pd

ROOT = Path(__file__).resolve().parent
cells = []
def md(s):
    cells.append({"cell_type":"markdown","metadata":{},"source":s.splitlines(keepends=True)})
def code(s):
    cells.append({"cell_type":"code","metadata":{},"source":s.splitlines(keepends=True),
                  "execution_count":None,"outputs":[]})

md("""# Zippto Night Owl — Free-delivery experiment
This analysis follows assigned users from launch through the end of the observed period. Users without orders remain in the analysis.""")
code("""from pathlib import Path
import sys, json
import pandas as pd
root = Path.cwd()
if not (root / 'stage5_run.py').exists():
    root = root.parent
sys.path.insert(0, str(root))
from stage5_run import (load_data, user_data, balance, outcomes, weekly,
                        economics_diagnostics, charts, OUT)
a, orders, post, fixed, costs = load_data()
u = user_data(a, post, fixed)
print('Assigned users', len(a), 'Delivered orders since launch', len(post))
print(a.experiment_group.value_counts().to_string())""")
md("""## Randomization checks
Compare city shares, pre-launch orders, gross GMV, activity and signup tenure. Standardized differences help assess practical imbalance. The sample-ratio test assumes a 50:50 allocation.""")
code("""bal, city, randomization = balance(a, orders)
print(city.to_string(index=False))
print(bal.to_string(index=False))
print(json.dumps(randomization, indent=2))""")
md("""## Outcomes
The primary metrics use all assigned users. AOV and contribution per order are ratios of totals. Active-purchaser frequency is supplementary because it conditions on post-assignment activity. Revenue and margin follow the cost sheet. Fixed costs are spread equally across assigned users.""")
code("""results = outcomes(u)
print(results[['metric','treatment','control','difference','difference_ci_low',
               'difference_ci_high','lift_pct','p_value','holm_p']].to_string(index=False))""")
md("""## Testing
Conversion uses a two-proportion z test. Other means use Welch tests. Ratios use user-level influence functions. The 2,000 within-arm user bootstrap resamples produce percentile intervals for non-conversion outcomes and lifts. Holm adjustment covers the ten primary metrics. Intervals are nominal.""")
code("""economics, night_test = economics_diagnostics(u, post)
print(economics.to_string(index=False))
print(json.dumps(night_test, indent=2))""")
md("""## Weekly effects
Weekly estimates use the same assigned-user denominator. The trend analysis keeps each user's eight-week history together. A declining lift is consistent with novelty fading, although the mechanism is unknown.""")
code("""w, contrasts, trend = weekly(a, post, fixed)
print(w[['week','arm','night_orders_per_user','night_conversion',
         'contribution_per_user']].to_string(index=False))
print(contrasts[['week','lift_pct','lift_ci_low','lift_ci_high']].to_string(index=False))
print(json.dumps(trend, indent=2))""")
code("""charts(w, contrasts)
print('Chart saved to', OUT / 'weekly_novelty.png')""")
md("""![Weekly experiment effects](weekly_novelty.png)

## Interpretation
Night orders per assigned user increased. The conversion difference is uncertain. Night contribution per assigned user declined under the cost-sheet assumptions. Overall contribution per user also declined in the nominal comparison, with a Holm-adjusted p-value above 0.05.

The late-period lift is smaller than the early-period lift. Week 8 alone has little observed lift. The data support a decline over these eight weeks and cannot establish longer-term persistence.

## Recommendation
Avoid a broad free-delivery rollout. Test a targeted offer with a margin guardrail and monitor demand, delivery quality and potential spillovers. Results describe assignment under the observed experimental mix.""")

def main():
    namespace = {"__name__":"__notebook__"}
    old = Path.cwd()
    try:
        os.chdir(ROOT)
        count = 0
        for i, cell in enumerate(cells):
            cell["id"] = f"experiment-{i:03d}"
            if cell["cell_type"] == "code":
                count += 1
                buf = io.StringIO()
                with redirect_stdout(buf):
                    exec(compile("".join(cell["source"]),f"notebook-cell-{i}","exec"),namespace)
                cell["execution_count"] = count
                cell["outputs"] = [{"output_type":"stream","name":"stdout","text":buf.getvalue().splitlines(keepends=True)}]
    finally:
        os.chdir(old)
    notebook = {"cells":cells,"metadata":{"kernelspec":{"display_name":"Python 3","language":"python","name":"python3"}},
                "nbformat":4,"nbformat_minor":5}
    (ROOT/"stage5"/"experiment_analysis.ipynb").write_text(json.dumps(notebook,indent=1,ensure_ascii=False),encoding="utf-8")
    city = namespace["city"]
    bal = namespace["bal"]
    rand = namespace["randomization"]
    lines = ["# Randomization balance report",
        "All assigned users are included. Treatment is free delivery. The 50:50 sample-ratio test assumes equal intended allocation.",
        f"Control {rand['assigned']['control']:,}; treatment {rand['assigned']['free_delivery']:,}. "
        f"Sample-ratio p = {rand['srm_p']:.6f}. City chi-square p = {rand['city_p']:.6f}.",
        "## City distribution",
        "| City | Control | Treatment | Control share | Treatment share |",
        "| --- | ---: | ---: | ---: | ---: |"]
    for r in city.itertuples():
        lines.append(f"| {r.city} | {r.control:,} | {r.free_delivery:,} | {r.control_share:.3%} | {r.treatment_share:.3%} |")
    lines += ["## Baseline characteristics",
        "| Characteristic | Control mean | Treatment mean | Standardized difference | Welch p |",
        "| --- | ---: | ---: | ---: | ---: |"]
    for r in bal.itertuples():
        p_text = f"{r.welch_p:.6g}" if pd.notna(r.welch_p) else "N/A"
        lines.append(f"| {r.characteristic} | {r.control_mean:.4f} | {r.treatment_mean:.4f} | {r.standardized_difference:.4f} | {p_text} |")
    lines += ["Pre-launch orders and gross GMV use the observed pre-launch window. Signup tenure is measured at launch. "
              "Standardized differences use the pooled within-group standard deviation. The pre-night count is zero in both arms.",
              "Observed differences are small. Pre-launch activity and tenure have small unadjusted p-values. "
              "Balance tests are descriptive and cannot verify the randomization mechanism."]
    (ROOT/"stage5"/"balance_report.md").write_text("\n\n".join(lines[:4])+"\n\n"+
        "\n".join(lines[4:]),encoding="utf-8")
    print("Executed and saved experiment_analysis.ipynb")

if __name__ == "__main__":
    main()
