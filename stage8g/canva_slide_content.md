# Canva executive presentation content

Implementation-ready copy for 16 slides. Use 16:9 format and the design tokens in figma/design_spec.md. Figures are source-analysis results rounded for display. No Power BI screenshots are included.

## 01  Zippto Night Owl

Layout  Cover

- Are late-night orders making or losing money?
- Executive decision brief
- Launch cohort · 28 Sep–22 Nov 2026 · IST

Sources  output/pdf/zippto_night_owl_final_report.pdf

Presenter note  Introduce the decision. The analysis uses project exports.

## 02  Night demand must cover the cost of staying open

Layout  Headline and two text columns

- Night runs from 00:00 to before 04:00 IST. Day covers all other hours.
- Measure demand and repeat purchasing, then assess contribution after fixed night-store costs.
- Evaluate whether free delivery improves outcomes for assigned users.

Sources  stage7_report.py, stage8c/definitions_and_scope.md

Presenter note  

## 03  The launch analysis covers eight weeks

Layout  Two scope panels

- 316,981 cleaned delivered orders across all 16 weeks.
- 173,726 delivered orders since launch across four cities.
- 42,000 users assigned to the experiment.

Sources  stage3/q01.csv, stage4/revenue_waterfall.csv, stage5/dashboard_groups.csv

Presenter note  The 16-week count answers Q1. The launch window starts 28 September 2026 at 00:00 IST.

## 04  Cleaning separated refunds from delivered orders

Layout  Sequential row-flow table

- 340,249 raw rows
- Removed 1,133 exact duplicates and 2,569 equivalent repeated IDs.
- Excluded 900 test and 8,661 cancelled rows after deduplication.
- Routed 10,005 refunds separately. Converted legacy_pos UTC timestamps to IST.

Sources  stage2/audit/row_flow.csv, stage2/audit/data_quality.md

Presenter note  Row flow is sequential. Raw issue counts in the quality audit can overlap.

## 05  Contribution deducts costs from platform revenue

Layout  Formula and definitions

- Net GMV = gross GMV less attributed refunded GMV.
- Platform revenue = 22% × (GMV − discounts). Net revenue adds delivery fees.
- Contribution = net revenue less rider, packaging and fixed night-store costs.
- Base revenue excludes refund revenue reversals.

Sources  stage2/processed/cost_sheet.json, stage4/revenue_waterfall.csv

Presenter note  Net GMV and net revenue are distinct. Refund reversals appear in the separate Stage 4 sensitivity.

## 06  Launch GMV reached ₹97.00M

Layout  Two tables with labelled balances

- Gross GMV ₹97,003,805.44; refunded GMV ₹1,882,781.03.
- Net GMV ₹95,121,024.41.
- Platform revenue ₹20,898,376.33 plus fees ₹2,505,470.00 gives net revenue ₹23,403,846.33.
- Contribution after listed costs ₹13,398,800.33.

Sources  stage4/revenue_waterfall.csv

Presenter note  Use a table or two linked bridges. Net GMV is a separate merchandise measure and does not feed platform revenue directly.

Visual data

{
  "type": "table",
  "columns": [
    "Measure",
    "INR"
  ],
  "rows": [
    [
      "Gross GMV",
      97003805.44
    ],
    [
      "Discounts",
      2011185.76
    ],
    [
      "Net sales",
      94992619.68
    ],
    [
      "Platform revenue",
      20898376.3296
    ],
    [
      "Delivery fees",
      2505470.0
    ],
    [
      "Net revenue",
      23403846.3296
    ],
    [
      "Rider costs",
      6728164.0
    ],
    [
      "Packaging",
      1216082.0
    ],
    [
      "Fixed night costs",
      2060800.0
    ],
    [
      "Contribution",
      13398800.3296
    ]
  ]
}

## 07  Night orders lost ₹21.52 each after fixed costs

Layout  Two-period comparison

- Night: 29,343 orders, 16.89% of launch orders.
- Night AOV ₹475.08 and contribution per order −₹21.52.
- Day: 144,383 orders, AOV ₹575.30 and contribution per order ₹97.17.
- Night contribution −₹631,513.43.

Sources  stage4/profitability_period.csv, stage3/q03.csv

Presenter note  

Visual data

{
  "type": "bar",
  "labels": [
    "Night",
    "Day"
  ],
  "values": [
    -21.521774515216578,
    97.17427785265578
  ],
  "unit": "INR per order"
}

## 08  Every city had negative night contribution per order

Layout  Ranked horizontal bars

- Hyderabad: −₹52.14 per night order.
- Gurugram: −₹50.65 per night order.
- Mumbai: −₹9.41 per night order.
- Bengaluru: −₹1.77 per night order.

Sources  stage4/profitability_city_period.csv

Presenter note  Each city incurred ₹515,200 fixed cost in the observed footprint. Hyderabad had the lowest margin per order.

Visual data

{
  "type": "bar",
  "labels": [
    "Hyderabad",
    "Gurugram",
    "Mumbai",
    "Bengaluru"
  ],
  "values": [
    -52.143089,
    -50.654696,
    -9.408401,
    -1.769188
  ],
  "unit": "INR per night order"
}

## 09  Fixed night costs exceed variable contribution

Layout  Cost bridge and break-even callout

- Night net revenue ₹3,336,581.57 less rider ₹1,701,894.00 and packaging ₹205,401.00.
- Variable contribution ₹1,429,286.57 less fixed cost ₹2,060,800.00.
- Break-even 42,308 night orders versus 29,343 observed.
- Highest contribution per order by four-hour band was ₹98.88 at 12:00–15:59.

Sources  stage4/revenue_waterfall.csv, stage4/break_even.csv, stage4/profitability_hour_band.csv

Presenter note  Break-even holds observed variable contribution per order and fixed footprint constant. It is a sensitivity, not a forecast.

Visual data

{
  "type": "bar",
  "labels": [
    "00-03",
    "04-07",
    "08-11",
    "12-15",
    "16-19",
    "20-23"
  ],
  "values": [
    -21.521775,
    98.444577,
    97.476608,
    98.878646,
    97.477409,
    95.174639
  ],
  "unit": "INR per order"
}

## 10  Most night customers ordered at night more than once

Layout  Large percentage and denominator

- 7,687 of 8,968 night customers repeated.
- Night repeat rate 85.72%.
- Observed repeat purchasing does not establish long-term retention or causality.

Sources  stage3/q08.csv

Presenter note  Repeat means at least two night orders during the observed launch period.

## 11  Night delivery was more often on time, with a higher refund share

Layout  Two paired comparisons

- On time: Night 80.31%, Day 66.58%.
- Refunded GMV share: Night 2.72%, Day 1.81%.
- On time means delivered duration at or below the promise. Refunds follow the original order.

Sources  stage3/q05.csv, stage3/q09.csv

Presenter note  Use separate panels with clearly named denominators.

Visual data

{
  "type": "paired_panels",
  "labels": [
    "On time",
    "Refunded GMV share"
  ],
  "series": {
    "Night": [
      80.31216985311659,
      2.718752410706824
    ],
    "Day": [
      66.58401612378188,
      1.8103980846462957
    ]
  },
  "unit": "percent"
}

## 12  Free delivery increased night orders per assigned user

Layout  Two bars and confidence interval

- Treatment 0.747 vs control 0.650 night orders per assigned user.
- Lift 14.85% with 95% bootstrap CI 9.99%–19.75%. Holm p 1.5e-09.
- 21,098 treatment and 20,902 control users. Include users with zero orders.
- Night conversion difference 0.35 percentage points, unadjusted p 0.377.

Sources  stage5/dashboard_groups.csv, stage5/statistical_results.csv

Presenter note  Assignment is randomized at user level. The conversion difference was not statistically significant.

Visual data

{
  "type": "bar",
  "labels": [
    "Free delivery",
    "Control"
  ],
  "values": [
    0.74670584889563,
    0.6501291742416994
  ],
  "unit": "night orders per assigned user"
}

## 13  Demand lift declined and profitability remains a concern

Layout  Early/late comparison and margin callout

- Night-order lift was 22.37% in weeks 1–4 and 7.46% in weeks 5–8.
- Change -14.91 percentage points, 95% CI -20.22 to -9.61.
- Total contribution per assigned user differed by −₹7.47. Unadjusted 95% CI −₹13.53 to −₹1.23. Holm p 0.122.
- Exploratory night contribution difference −₹12.48 per assigned user.

Sources  stage5/novelty_tests.json, stage5/statistical_results.csv, stage5/night_economics_test.json

Presenter note  The decline is consistent with a diminishing effect. It does not establish a novelty mechanism. The total contribution result does not pass Holm adjustment at 0.05.

Visual data

{
  "type": "bar",
  "labels": [
    "Weeks 1–4",
    "Weeks 5–8"
  ],
  "values": [
    22.372313484295915,
    7.459495589923448
  ],
  "unit": "relative lift, percent"
}

## 14  Continue night operations with changes and pause broad free delivery

Layout  Decision and pilot plan

- Test concentrated night coverage and rider utilization using city-level economics.
- Trial targeted fee offers with contribution per assigned user as a guardrail.
- Monitor on-time delivery and refunded GMV. Recalculate break-even for the pilot footprint.

Sources  output/pdf/zippto_cfo_memo.pdf, stage4/break_even.csv, stage5/statistical_results.csv

Presenter note  This is a proposed pilot, not a forecast of the effect of operational changes.

## 15  The decision depends on cost and experiment assumptions

Layout  Risk register

- Historical store activation and closure dates are unavailable. The cost calendar assumes enabled stores operate each launch night.
- Base platform revenue excludes refund reversals. Review the Stage 4 refund sensitivity before committing capital.
- Experiment findings apply to assigned users. Longer-term retention and the reason for declining lift remain uncertain.
- Power BI Desktop verification, refresh and DAX execution remain pending. No PBIX exists.

Sources  stage8b/store_night_cost.md, stage4/break_even.csv, stage5/novelty_tests.json, stage8f/known_issues.md

Presenter note  

## 16  Decision requested: approve a targeted utilization pilot

Layout  Closing decision with appendix references

- Approve a limited pilot with contribution and service guardrails.
- Review city economics and customer outcomes before expanding coverage.
- Appendix references: Stage 3 business questions, Stage 4 unit economics, Stage 5 experiment and Stage 7 CFO memo.

Sources  output/pdf/zippto_cfo_memo.pdf, output/pdf/zippto_night_owl_final_report.pdf

Presenter note  All figures come from local analytical exports. No Power BI screenshots are included.
