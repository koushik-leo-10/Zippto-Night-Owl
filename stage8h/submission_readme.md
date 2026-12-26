# Zippto Night Owl

## Executive overview

Zippto evaluated whether midnight delivery covers the costs of keeping enabled stores open. The analysis combines delivered orders, original-order refunds, hourly rider costs, a cost sheet and a user-level free-delivery experiment.

## Business question and objectives

Measure night demand, revenue, customer repeat use, delivery performance and contribution. Evaluate free delivery and recommend where to test operational changes.

## Data and cleaning

The local source workspace contains orders, customers, stores, riders, assignments, hourly costs and the cost sheet. Stage 2 removes exact and equivalent duplicates, excludes test and cancelled rows, separates linked refunds, standardizes city names and converts source-specific timestamps to IST. Missing promo codes remain null. See 02_Data_and_Documentation for schema counts and audit decisions. Record-level data are deliberately excluded from this package.

## Definitions

Night is 00:00 inclusive to 04:00 exclusive IST. Day covers all other hours. Launch begins 28 September 2026 at 00:00 IST. The launch metrics use delivered orders. Refunds follow the original order. AOV is gross GMV divided by orders, net GMV subtracts refunded GMV, and refund rate is refunded GMV divided by gross GMV.

## Analysis and economics

SQLite uses integer paise for the Stage 3 queries. Stage 4 computes platform revenue as 22% × (GMV − discounts), adds delivery fees, and subtracts rider, packaging and fixed night-store costs. Base revenue excludes refund reversals. The fixed calendar includes all eligible store-nights, even when no orders occur. Historical store opening and closure dates are unavailable, so the current enabled flag is applied throughout the launch window.

## Model and measures

05_PowerBI contains the PBIP, semantic model, M scripts, DAX and model documentation. The model has 24 relationships and 125 measures. The order, refund, assignment, store-night and allocation facts support date, time, city, customer, store, rider and experiment analysis. Do not sum full store-night cost and its allocation together. Static checks passed. DAX and M execution remain pending.

## Dashboard pages

The six authored pages cover Executive Overview, Demand and Revenue, Unit Economics, Customer Behaviour, Delivery Operations, and Experiment and Growth. Two drill-through and six tooltip pages are defined. Navigation, slicers and interactions are authored in PBIR. Rendering and interaction testing remain pending.

## Experiment

All 42,000 assigned users remain in the denominator, including zero-order users. Stage 5 uses a two-proportion z test, Welch tests, user bootstrap intervals and Holm correction for ten primary outcomes. Weekly analyses and night contribution are exploratory. See 09_Validation_and_QA/experiment_review.md.

## Findings and recommendation

Launch gross GMV was ₹97,003,805.44 and net GMV ₹95,121,024.41. Night orders represented 16.89% of launch orders. Night contribution was −₹631,513.43, or −₹21.52 per order, versus ₹97.17 per day order. All four cities had negative night contribution per order. Night repeat was 85.72%. Free delivery lifted night orders per assigned user by 14.85%, while exploratory night contribution per assigned user fell ₹12.48.

Continue night operations with a targeted utilization pilot and pause broad free delivery. Test Bengaluru first, then Mumbai, based on observed margin per night order. Review Hyderabad and Gurugram coverage and rider costs. Monitor contribution, on-time delivery and refunds before expanding.

## Tools and files

- 01_Project_Overview contains the brief and original questions.
- 02_Data_and_Documentation contains schema, cleaning and cost documentation.
- 03_SQL_Analysis contains queries, schema and results.
- 04_Python_Analysis contains scripts, notebooks with outputs cleared, and aggregate references.
- 05_PowerBI contains the PBIP, M, DAX, model documentation and labelled design previews.
- 06_Figma_Design contains a design specification, tokens and six schematic SVGs.
- 07_Canva_Presentation contains the 16-slide outline and content. No native Canva presentation exists.
- 08_Executive_Memo contains the CFO memo and final analytical report.
- 09_Validation_and_QA contains execution evidence, reconciliation, limitations and evaluation.
- 10_Final_README contains the source-workspace reproduction guide.

## Reproduction and Power BI

The package excludes restricted record-level source data. Keep the original local workspace available. The PBIP currently points to that workspace. If it moves, run the following from the submission folder with the actual local source path.

```powershell
python -B 05_PowerBI/relink_powerbi.py "E:\India AI Open"
```

This changes only the submission model's source-root expressions. Open 05_PowerBI/project/Zippto Night Owl.pbip in Desktop, refresh and run the reconciliation query and manual checklist. No successful Desktop model load, DAX execution, refresh or interaction test has been established. No PBIX exists.

The Python scripts retain their original workspace-relative paths. Run them from the original workspace according to 10_Final_README/Source_workspace_readme.md. The copies in this package are for review. Do not run them as a standalone pipeline without restoring the source workspace layout.

## Limitations and readiness

The submission is **Not ready – critical work remains** for a verified interactive Power BI deliverable. The installed Desktop executable did not leave a running model after a launch attempt. Figma and Canva are specifications and slide content only. The SVGs and PNGs are design or analytical previews, never Power BI screenshots. See 09_Validation_and_QA/readiness_and_score.md for the 82/100 internal assessment and next actions.
