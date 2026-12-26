# Zippto Night Owl final review

## Project overview

This project evaluates the economics and customer outcomes of Zippto's late-night delivery launch for the AccioJob India AI Open Hackathon.

## Business problem

Are late-night orders making or losing money after the cost of operating enabled stores overnight?

## Objectives

Measure demand, service, repeat use, contribution and the free-delivery experiment. Provide a reproducible recommendation for finance and operations.

## Datasets

The original orders, customers, stores, riders, experiment assignment, hourly rider costs and cost sheet are in stage1/original. Stage 2 separates delivered orders and linked refunds and standardizes the reference dimensions. See stage1/reports and stage2/README.md for schemas and lineage. Record-level files are restricted local inputs and are excluded from the submission package.

## Cleaning

Stage 2 removed 1,133 exact duplicates and 2,569 equivalent repeated IDs, excluded test and cancelled records, routed refunds to a separate table, standardized cities and converted legacy_pos UTC timestamps to IST. The delivered output has 316,981 orders. Missing promo codes remain null. See stage2/audit/data_quality.md for overlapping issue counts and decisions.

## Business definitions

Night is 00:00 inclusive to 04:00 exclusive IST. Day is all other hours. Launch begins 28 September 2026 at 00:00 IST. The launch analysis uses cleaned delivered orders. Refunds follow the original order's city, date and period. AOV is gross GMV divided by delivered orders. Refund rate is refunded GMV divided by gross GMV.

## SQL and Python methodology

Stage 3 uses SQLite with integer paise for merchandise and costs. Stage 4 uses cost-sheet revenue of 22% × (GMV − discounts), plus delivery fees. Rider cost follows local hour, packaging is ₹7 per order, and fixed cost is ₹2,300 per enabled store-night. The full eligible calendar includes empty nights. Base revenue excludes refund reversals. Stage 4 separately tests a refund sensitivity. Stage 8H re-executed the 12 saved SQL queries read-only and reran the independent validators on a temporary copy.

## Data model

The Stage 8F PBIP contains order, refund, assignment, store-night and fixed-cost-allocation facts with date, time, city, customer, store, rider and experiment dimensions. It also retains reference tables. The model has 24 relationships. See stage8b/model.md and stage8f/model_review.md. Fixed-cost allocation and the full store-night fact must not be added together.

## DAX documentation

The model contains 125 measures. The Stage 8C catalog and measures.dax document the original library. Stage 8D–8F add report support measures. Static reference checks passed. DAX and Power Query execution remain unverified. The 139 reference checks have no executed DAX values.

## Dashboard pages

The PBIP defines Executive Overview, Demand and Revenue, Unit Economics, Customer Behaviour, Delivery Operations, and Experiment and Growth. It also defines two drill-through and six tooltip pages. Navigation and slicers are authored in PBIR. Runtime rendering, filtering, navigation and refresh remain pending.

## Experiment methodology

The analysis follows all 42,000 assigned users, including zero-order users. Stage 5 reports a two-proportion z test for conversion, Welch tests and user bootstrap intervals for user metrics, influence-function tests for ratios and Holm adjustment across ten primary outcomes. Weekly and night-contribution analyses are exploratory. See stage5/README.md and stage8h/experiment_review.md.

## Key findings

Launch GMV was ₹97,003,805.44 and net GMV ₹95,121,024.41. Night orders were 16.89% of launch orders. Night contribution was −₹631,513.43, or −₹21.52 per order, versus ₹97.17 per day order. All four cities had negative night contribution per order. Night repeat was 85.72% of night customers. Free delivery increased night orders per assigned user by 14.85%, while exploratory night contribution per user fell ₹12.48.

## Business recommendations

Continue night operations with a targeted utilization pilot and pause broad free delivery. Prioritize testing Bengaluru, closest to night break-even, followed by Mumbai. Review Hyderabad and Gurugram coverage and rider utilization. Test targeted fee offers against contribution and service guardrails. Validate store eligibility and refund accounting before expansion.

## Tools

Python, pandas, SQLite, SQL, Jupyter, Power Query M, DAX and Power BI PBIP/PBIR are used. Figma design specifications and editable SVG references and a Canva-ready slide outline are provided locally.

## Limitations

Store activation and closure histories are absent. The fixed-cost calendar assumes enabled stores operate on every launch night. There are 896 eligible store-nights and no observed empty nights. No PBIX, native Figma file or Canva presentation exists in the inspected workspace. Power BI Desktop was detected, but the launch attempt did not yield a running model. DAX, M, rendering, interactions and refresh remain unverified.

## Reproduction

Run from the original workspace with Python, pandas, NumPy, SciPy, matplotlib, jsonschema, referencing and pypdf installed. Use the local input files under stage1 and stage2. The scripts below do not overwrite prior stages.

```powershell
python -B stage8h/validate_sql_and_inventory.py
python -B stage8h/run_isolated_checks.py
python -B stage8h/check_presentation.py
```

The isolated checks copy source folders temporarily and run validators on the copy. They require sufficient local disk space. The SQL check opens the SQLite database read-only. To reproduce the original analysis, follow the Stage 2–5 READMEs in order in a separate workspace copy.

## Project structure

The submission folder groups overview, documentation, SQL, Python, Power BI, design assets, slide content, memo and QA. The source inventory records actual workspace paths and hashes. Record-level data are not bundled. The PBIP points to the original local workspace through its M source root. Use the relinking instructions in 05_PowerBI when moving the project.
