# Presentation and design QA

## Verification performed

The local package contains 16 slides and six SVG references. The automated checks in qa_results.json passed 19 of 19 checks. They cover slide numbering, source file existence, chart series lengths, SVG XML and labels, reference layout bounds, margin additivity and signed refund reconciliation. These are static checks, not rendered presentation tests.

The slide content uses Stage 3–5 aggregate outputs and Stage 7 report references. The deck generator checks the launch order count against Q3, the margin period sum, net GMV attribution and the all-city cost-sheet break-even count. Display amounts are rounded. Source CSV and JSON files retain the underlying precision.

## Design review

The six references use the approved navy, orange, teal and red palette. The design specification recommends darker teal for small marks on white and signs or labels for negative values. SVG plot areas and KPI values are placeholders. The reference canvas includes a 40 px explanatory footer outside the PBIP canvas.

The slide copy separates merchandise GMV, refunded GMV, platform revenue and contribution. The experiment section identifies the assigned-user denominator and distinguishes the unadjusted interval from the Holm-adjusted significance result. The decline in lift is described as consistent with a diminishing effect without asserting its cause.

## Checks still required

No Canva slide rendering or Figma prototype was available for visual QA. After creating the designs, review text wrapping, chart labels, contrast, reading order, slide transitions and source lines at presentation size. Check that negative bars start from zero and that financial subtotals are not added twice. Review actual Power BI visuals only after Desktop verification.
