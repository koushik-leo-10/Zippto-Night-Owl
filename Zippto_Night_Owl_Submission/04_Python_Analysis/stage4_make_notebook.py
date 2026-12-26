"""Build and execute a portable notebook using only Python's standard library and Pandas."""
from pathlib import Path
from contextlib import redirect_stdout
import io
import json
import os

ROOT = Path(__file__).resolve().parent
cells = []
def md(source):
    cells.append({"cell_type":"markdown","metadata":{},"source":source.splitlines(keepends=True)})
def code(source):
    cells.append({"cell_type":"code","metadata":{},"source":source.splitlines(keepends=True),
                  "execution_count":None,"outputs":[]})

md("""# Zippto Night Owl — Contribution margin
This notebook calculates launch-cohort economics from the cleaned Stage 2 data mirrored in the read-only Stage 3 SQLite database. The cost-sheet result is the base case. Refund sensitivity uses an explicit additional assumption.""")
code("""from pathlib import Path
import sys, json
import pandas as pd
root = Path.cwd()
if not (root / 'stage4_run.py').exists():
    root = root.parent
sys.path.insert(0, str(root))
from stage4_run import open_analysis, report, inr_report, break_even, validate, DATA, OUT
db = open_analysis()
costs = json.loads((DATA / 'cost_sheet.json').read_text(encoding='utf-8'))
print(json.dumps(costs, indent=2))
print(pd.read_csv(DATA / 'cost_rider_by_hour.csv').to_string(index=False))""")
md("""## Cost inputs
The cost sheet applies its percentage to GMV after discounts and adds delivery fees. Rider costs follow the local placement hour. Packaging is charged per delivered order. No other costs are specified in the sheet.""")
code("""print((OUT / 'views.sql').read_text(encoding='utf-8'))""")
md("""## Store-night calendar
Every enabled store is crossed with every date from launch through the final observed service date. The store file has a night-enabled flag and no opening or closing dates. The calendar therefore assumes the flag applies throughout the launch period.""")
code("""calendar = pd.read_sql_query('SELECT * FROM s4_calendar', db)
print(calendar.groupby('city').agg(store_nights=('orders','size'),
    night_orders=('orders','sum'), zero_order_nights=('orders', lambda s: s.eq(0).sum()),
    fixed_units=('fixed_u','sum')).assign(fixed_inr=lambda x: x.fixed_units/10000).to_string())
print(calendar.service_date.min(), calendar.service_date.max())""")
md("""Occupied store-nights allocate their fixed cost equally to their own orders. If a store-night has zero orders, its cost remains in the calendar and is spread equally over hours 00–03 for hourly reporting only. These synthetic rows have zero orders. There are no zero-order store-nights in the observed calendar.""")
md("""## Revenue waterfall
Gross merchandise value and signed refunds are shown separately. The cost-sheet sales base is gross GMV less discounts. Platform revenue is the stated percentage of that base. Delivery fees are added to obtain revenue. The base case does not reverse revenue for refunds.""")
code("""groups = ['total','period','city','hour','hour_band','city_period','city_hour','city_hour_band']
raw_reports = {group:report(db,group) for group in groups}
period = inr_report(raw_reports['period'])
print(period[['order_period','orders','gmv_inr','refund_inr','net_gmv_inr','discount_inr',
    'sales_inr','platform_inr','fee_inr','revenue_inr','rider_inr','packaging_inr',
    'fixed_inr','margin_inr']].to_string(index=False))""")
md("""## Profitability
Contribution equals platform revenue plus fees less rider, packaging and fixed night-store costs. Hourly fixed costs follow the allocation described above. The six four-hour bands use IST clock hours.""")
code("""print(period[['order_period','orders','revenue_per_order_inr','cost_per_order_inr',
    'margin_per_order_inr','margin_inr']].to_string(index=False))
print(inr_report(raw_reports['city_period'])[['city','order_period','orders','margin_inr',
    'margin_per_order_inr']].to_string(index=False))
bands = inr_report(raw_reports['hour_band'])
print(bands[['hour_band','orders','margin_inr','margin_per_order_inr']].to_string(index=False))
print(inr_report(raw_reports['hour'])[['hour','orders','margin_inr','margin_per_order_inr']].to_string(index=False))""")
md("""## Break-even
Divide the fixed cost by the observed average contribution before fixed costs and round up to a whole order. This holds the mix, prices, costs, 16 enabled stores and 56 nights constant. The refund scenario assumes a 22% reversal of gross refunded GMV, no fee reversal and no variable-cost recovery. Actual refund accounting is not specified.""")
code("""be = break_even(db, round(costs['gross_margin_on_goods']*100))
print(be.to_string(index=False))
scenario = period[['order_period','orders','refund_inr','margin_inr']].copy()
scenario['assumed_reversal_inr'] = scenario.refund_inr * costs['gross_margin_on_goods']
scenario['scenario_margin_inr'] = scenario.margin_inr + scenario.assumed_reversal_inr
print(scenario.to_string(index=False))""")
md("""## Validation
Independent Pandas checks reconcile the calendar, costs, order counts, refunds and grouped results. Fractional per-order fixed allocations are for reporting and reconcile to the full calendar cost.""")
code("""checks = validate(db, raw_reports, calendar, be)
print(f'{len(checks)} checks passed')
db.close()""")
md("""## Business conclusion
Night orders generate positive contribution before fixed costs but lose money after the full enabled-store calendar is charged. Hyderabad has the lowest margin per night order. Test demand concentration, staffing costs and delivery-fee changes before expansion. The break-even target depends on maintaining the observed variable contribution and the same operating footprint. Refund reversals and other unlisted costs require finance confirmation.""")

def main():
    namespace = {"__name__":"__notebook__"}
    old = Path.cwd()
    try:
        os.chdir(ROOT)
        count = 0
        for i, cell in enumerate(cells):
            cell["id"] = f"stage4-{i:03d}"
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
    (ROOT / "stage4" / "contribution_margin.ipynb").write_text(json.dumps(notebook,indent=1,ensure_ascii=False),encoding="utf-8")
    print("Executed and saved contribution_margin.ipynb")

if __name__ == "__main__":
    main()
