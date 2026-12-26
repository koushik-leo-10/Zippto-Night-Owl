"""Generate the answer table, exact metrics and line-by-line SQL guide."""
from pathlib import Path
from fractions import Fraction
from decimal import Decimal, localcontext
from html import escape
import csv
import pandas as pd
from stage3_run import get_queries

OUT = Path(__file__).resolve().parent / "stage3"
queries = get_queries()
results = {q:pd.read_csv(OUT / f"q{q:02d}.csv") for q in range(1,13)}
metrics = []

def decimal_text(f, places=6):
    with localcontext() as ctx:
        ctx.prec = 40
        return f"{Decimal(f.numerator)/Decimal(f.denominator):.{places}f}"

def add(q, metric, segment, value, unit):
    f = Fraction(value)
    metrics.append([q, metric, segment, str(f), decimal_text(f, 12), unit])
    return f

def pct(n, d):
    return Fraction(int(n)*100, int(d))

def money_paise(x):
    return int(Decimal(str(x))*100)

answers = {}
r = results[1].iloc[0]
add(1,"delivered_orders","all",int(r.delivered_orders),"orders")
answers[1] = f"{r.delivered_orders:,} delivered orders."
parts = []
for r in results[2].itertuples():
    for metric in ["gross_gmv","refunded_gmv","net_gmv"]:
        add(2,metric,r.city,Fraction(money_paise(getattr(r,metric)),100),"INR")
    parts.append(f"{r.city} ₹{r.net_gmv:,.2f}")
answers[2] = " > ".join(parts)
r = results[3].iloc[0]
f = add(3,"night_share","all",pct(r.night_orders,r.total_orders),"%")
answers[3] = f"{decimal_text(f)}% ({int(r.night_orders):,}/{int(r.total_orders):,} × 100)."
parts = []
for r in results[4].itertuples():
    f = add(4,"aov_gmv",r.order_period,Fraction(int(r.gross_paise),100*int(r.orders)),"INR/order")
    parts.append(f"{r.order_period} ₹{decimal_text(f)}")
answers[4] = "; ".join(parts) + "."
parts = []
for r in results[5].itertuples():
    f = add(5,"on_time_rate",r.order_period,pct(r.on_time,r.orders),"%")
    parts.append(f"{r.order_period} {decimal_text(f)}% ({r.on_time:,}/{r.orders:,})")
answers[5] = "; ".join(parts) + "."
parts = []
for r in results[6].itertuples():
    f = add(6,"contribution_margin_per_order",r.order_period,Fraction(int(r.margin_units),10000*int(r.orders)),"INR/order")
    parts.append(f"{r.order_period} ₹{decimal_text(f)}")
answers[6] = "; ".join(parts) + "."
for r in results[7].itertuples():
    add(7,"contribution_margin_per_night_order",r.city,Fraction(int(r.margin_units),10000*int(r.orders)),"INR/order")
r = results[7].iloc[0]
answers[7] = f"{r.city}, ₹{decimal_text(Fraction(int(r.margin_units),10000*int(r.orders)))} per night order."
r = results[8].iloc[0]
f = add(8,"night_repeat_rate","all",pct(r.repeat_customers,r.night_customers),"%")
answers[8] = f"{decimal_text(f)}% ({int(r.repeat_customers):,}/{int(r.night_customers):,} customers)."
parts = []
for r in results[9].itertuples():
    f = add(9,"refund_rate",r.order_period,pct(money_paise(r.refunded_gmv),money_paise(r.gross_gmv)),"%")
    parts.append(f"{r.order_period} {decimal_text(f)}%")
answers[9] = "; ".join(parts) + "."
r = results[10].iloc[0]
for metric, val in [("duplicate_rows",r.duplicate_rows_removed),("exact_rows",r.exact_rows),("equivalent_rows",r.equivalent_rows)]:
    add(10,metric,"all",int(val),"rows")
answers[10] = f"{r.duplicate_rows_removed:,} rows ({r.exact_rows:,} exact + {r.equivalent_rows:,} equivalent IDs)."
r = results[11].iloc[0]
add(11,"utc_raw_rows","all",int(r.utc_raw_rows),"rows")
answers[11] = f"{r.utc_raw_rows:,} raw UTC rows."
rates = {}
for r in results[12].itertuples():
    rates[r.experiment_group] = Fraction(int(r.night_orders),int(r.assigned_users))
    add(12,"night_orders_per_assigned_user",r.experiment_group,rates[r.experiment_group],"orders/user")
lift = 100*(rates["free_delivery"]/rates["control"]-1)
add(12,"lift","free_delivery_vs_control",lift,"%")
answers[12] = (f"Free delivery {decimal_text(rates['free_delivery'])}; control {decimal_text(rates['control'])} "
               f"orders/user; lift {decimal_text(lift)}%.")

with (OUT / "final_metrics.csv").open("w",newline="",encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerow(["q_no","metric","segment","exact_value_fraction","decimal_value_12dp","unit"])
    writer.writerows(metrics)

questions = [
    "How many delivered orders across all 16 weeks?",
    "What is net GMV by city since launch?",
    "What percentage of orders are night orders?",
    "What is night and day AOV?",
    "What is night and day on-time delivery percentage?",
    "What is contribution margin per night and day order?",
    "Which city has the lowest margin per night order?",
    "What is the night repeat rate?",
    "What is the night and day refund rate?",
    "How many duplicate rows were removed?",
    "How many raw rows have UTC timestamps?",
    "What are night orders per assigned user and lift?"
]
interpretations = [
    "Counts unique delivered orders after exclusions across the full observation period.",
    "Bengaluru leads net merchandise value. Refunds are attributed to the original order city and launch cohort.",
    "Night represents about one-sixth of delivered orders since launch.",
    "Day orders have higher gross merchandise value per order. Discounts and fees are excluded from AOV.",
    "Night orders more often meet the promise. Equality counts as on time.",
    "Night margin is negative after fixed enabled-store costs; day margin is positive under the cost-sheet formula.",
    "Hyderabad has the lowest margin per night order under the same fixed-cost allocation.",
    "The denominator includes customers with at least one night order since launch.",
    "Night has the higher refunded share of gross GMV. These are value-weighted rates.",
    "Exact copies and equivalent normalized IDs are both included in the pipeline removal count.",
    "All Z-suffixed raw timestamps come from legacy_pos.",
    "Free delivery has a higher observed order rate per assigned user. Users with zero orders remain in the denominator."
]
notes = [
    ("Count completed purchases over the entire dataset.", "orders", "No join. Each cleaned row is one delivered order."),
    ("Rank merchandise value after refunds, excluding discounts and fees.", "since_orders, since_refunds",
     "Join city aggregates. Refund city and launch status come from the original order."),
    ("Measure night share among delivered orders since launch.", "since_orders", "No join."),
    ("Measure gross merchandise value per delivered order.", "since_orders", "No join."),
    ("Measure the fraction delivered within the promise.", "since_orders", "No join."),
    ("Measure revenue less rider, packaging and fixed night-store costs per order.",
     "order_economics, store_nights, cost_config", "The economics view joins hourly costs and constants. Cross join the one-row fixed-cost total."),
    ("Compare city-level night margin per order.", "order_economics, store_nights, cost_config",
     "Join city-level night aggregates to city-level fixed costs."),
    ("Measure repeat night purchasing among night customers.", "since_orders", "Group by customer before counting. No join."),
    ("Measure refunded GMV as a share of gross GMV.", "since_orders, since_refunds",
     "Join period aggregates. Refund period is the original order period."),
    ("Count rows removed as duplicates by the cleaning pipeline.", "dispositions", "No join. This audit includes all raw statuses before test exclusions."),
    ("Count raw UTC timestamp rows.", "raw_orders", "No join. The Z suffix identifies UTC in this file."),
    ("Measure orders per assigned user and relative lift.", "since_orders, assignments",
     "Left join per-user night counts to every assignment, including zero-order users.")
]
# One explanation per physical SQL line, in the order shown in queries.sql.
explanations = {
1:["Count rows as delivered orders.","Read the cleaned full-period order table."],
2:["Start a gross-value common table expression.","Sum gross paise by city for the launch cohort.",
   "Start the refund aggregate.","Use original city and sum signed refund paise.",
   "Group refunds for the same original-order cohort.","Finish the aggregates.",
   "Select the city and convert gross paise to rupees.","Negate signed refunds and replace missing refunds with zero.",
   "Add signed refunds to gross value.","Keep every gross city when matching refund totals.",
   "Rank by net GMV descending, then city for ties."],
3:["Count all eligible orders.","Count Night rows using a conditional sum.",
   "Divide night count by total and multiply by 100.","Read delivered orders since launch."],
4:["Select period, count and gross paise.","Divide gross value by count and convert paise to rupees.",
   "Read launch-cohort orders.","Aggregate separately for Day and Night.","Sort the period labels."],
5:["Select period and order count.","Count rows meeting the promise, including equality.",
   "Divide on-time count by all orders in the period.","Read launch-cohort orders.",
   "Group by period.","Sort the period labels."],
6:["Start the period-level aggregate.","Count orders per period.",
   "Sum revenue and variable costs in 1/10,000 INR units.","Read economics and group by period.",
   "Start the fixed-cost aggregate.","Multiply store-night count by cost in the same units.",
   "Read all enabled store-nights, including zero-order nights.","Finish the aggregates.",
   "Select period totals.","Apply fixed cost only to Night.","Calculate total contribution in integer units.",
   "Repeat the contribution numerator for the per-order calculation.","Convert units to rupees and divide by orders.",
   "Attach the single fixed-cost total to each period.","Sort periods."],
7:["Start the city night-order aggregate.","Count orders and sum contribution before fixed cost.",
   "Filter to Night and group by city.","Start the city fixed-cost aggregate.",
   "Count enabled store-nights in each city.","Multiply by the fixed cost per store-night.",
   "Group the store-nights by city.","Finish the aggregates.","Select city, order count and fixed-cost inputs.",
   "Subtract fixed costs from pre-fixed contribution.","Divide the rupee contribution by night orders.",
   "Join matching cities.","Sort lowest margin first."],
8:["Start the customer aggregate.","Count night orders per customer.","Filter to since-launch Night orders and group.",
   "Finish the customer aggregate.","Count customers with at least one night order.",
   "Count customers with at least two.","Divide repeat customers by night customers and multiply by 100.",
   "Read the one-row-per-customer aggregate."],
9:["Start the gross aggregate.","Sum gross paise by original order period.","Start the refund aggregate.",
   "Use original period and turn negative refunds into positive amounts.","Group refunds by original period.",
   "Finish the aggregates.","Select period and gross rupees.","Convert refunded paise to rupees, using zero if absent.",
   "Divide refund value by gross value and multiply by 100.","Keep periods without refunds too.",
   "Sort periods."],
10:["Count removed duplicate rows.","Count exact copies.","Count equivalent-ID rows.",
    "Read the cleaning disposition ledger.","Restrict to the two duplicate removal reasons."],
11:["Count raw UTC rows.","Count how many came from legacy_pos.","Read raw timestamp records.",
    "Select timestamps ending in Z."],
12:["Start the per-user aggregate.","Count night orders for each customer.",
    "Filter to Night since launch and group by customer.","Start group totals.",
    "Count assigned users in each group.","Sum night orders, using zero for unmatched users.",
    "Left join counts to assignments.","Group by experiment arm.","Start the lift inputs.",
    "Extract free-delivery night orders.","Extract free-delivery assigned users.",
    "Extract control night orders.","Extract control assigned users.","Read group totals.",
    "Finish the lift inputs.","Select each group's counts.","Calculate orders per assigned user.",
    "Calculate relative lift from the two rates using integer counts.","Attach the lift inputs to both groups.",
    "Sort group labels."]
}

lines = ["# Twelve-question answer table",
         "Displayed ratios are rounded to six decimals. Exact rational values are in final_metrics.csv. Money is INR.",
         "| Q.No | Business Question | Final Answer | SQL Query | Interpretation |",
         "| ---- | ----------------- | ------------ | --------- | -------------- |"]
for q in range(1,13):
    sql = escape(" ".join(queries[q].splitlines()))
    lines.append(f"| {q} | {questions[q-1]} | {answers[q]} | <code>{sql}</code> | {interpretations[q-1]} |")
(OUT / "answers.md").write_text("\n".join(lines),encoding="utf-8")

guide = ["# SQL query guide", "Queries use the SQLite views defined in views.sql. All lines below correspond to queries.sql."]
for q in range(1,13):
    meaning,tables,joins = notes[q-1]
    sql_lines = queries[q].splitlines()
    assert len(sql_lines) == len(explanations[q]), (q,len(sql_lines),len(explanations[q]))
    guide += [f"## Q{q:02d} — {questions[q-1]}", meaning, f"Tables and views used — {tables}.",
              f"Joins — {joins}", "~~~sql\n"+queries[q]+"\n~~~", "Line-by-line explanation"]
    guide += [f"{i}. `{line.strip()}` — {explanation}" for i,(line,explanation) in
              enumerate(zip(sql_lines,explanations[q]),1)]
(OUT / "query_guide.md").write_text("\n\n".join(guide),encoding="utf-8")
query_dir = OUT / "individual_queries"
query_dir.mkdir(exist_ok=True)
for q, sql in queries.items():
    (query_dir / f"q{q:02d}.sql").write_text(sql+"\n", encoding="utf-8")
print("Wrote answers.md, query_guide.md and final_metrics.csv")
