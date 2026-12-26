# Stage 8H final review

## Readiness

**Not ready – critical work remains.** The SQL/Python analysis is reproducible against the local source workspace and the submission folder is assembled. The central interactive Power BI deliverable has not been demonstrated in Desktop. The PBIP is available for verification. No PBIX exists.

## Deliverables

| Deliverable | Status | Evidence |
| --- | --- | --- |
| Original datasets and brief | Completed and verified | stage1/original and stage1/problem_overview_text.txt |
| Cleaning and audit | Completed and verified | stage2/processed, row flow and quality audit |
| Twelve SQL answers | Completed and verified | 12 read-only query executions match saved outputs |
| Unit economics and experiment | Completed and verified | Stage 4–5 exports and rerun source checks |
| Streamlit implementation | Completed and verified | Seven automated tests passed on a temporary copy |
| Executive report and CFO memo | Completed and verified | Two PDFs; memo text checked against key figures |
| Stage 8A inspection | Partially completed | No standalone Stage 8A folder or report found in the workspace; later architecture and review documents contain source references |
| Power Query and DAX | Completed but not runtime-verified | M scripts, 91-measure library and 125 measures in the final model |
| Power BI report | Completed but not runtime-verified | Stage 8F PBIP with six main pages, two drill-through pages and six tooltips |
| Desktop verification and PBIX | Blocked by unavailable software access | Desktop executable detected, but the attempted temporary launch did not yield a running model; no PBIX found |
| Figma | Partially completed | Design specification, tokens and six SVG references; no native Figma file found |
| Canva | Partially completed | 16-slide content and structured outline; no native presentation found |
| Standalone submission | Partially completed | Curated folder excludes record-level inputs and depends on the local source workspace |

## Evidence and discrepancies

All nine extracted archive files matched the original ZIP by SHA-256, and the brief text matched the original PDF. The read-only SQL rerun passed 12 of 12 comparisons. The isolated validators passed 84 architecture checks, 25 relationship checks, 139 Python reconciliation checks, 4,524 PBIR structural checks and 124 source checks. The 91-measure library passed static lint. The local slide package passed 19 checks, and 15 presentation and memo checks passed. Seven Streamlit automated tests passed.

The 139 DAX results remain NOT RUN. No successful Power Query execution, refresh, rendering, navigation, drill-through or slicer test is evidenced. The Desktop executable was found at version 2.161.851.0. A launch of a temporary project returned a process ID but no running Desktop or Analysis Services process remained available for testing. This does not establish the cause of the failed launch.

The original store file has no historical activation or closure dates. The 896 store-night calendar uses the enabled flag for all 56 launch dates. No empty store-nights occur in the observed data. The empty-night allocation branch is supported by an isolated synthetic unit test, pending a Desktop test. Stage 4 base revenue excludes refund reversals. Stage 5 total contribution has nominal p = 0.0204 and Holm p = 0.1221, so the adjusted result is not significant at 0.05.

## CFO decision

Continue night operations with a limited utilization pilot. Pause broad free delivery. Night contribution was −₹631,513.43 after ₹2,060,800 in fixed cost, or −₹21.52 per order. Bengaluru was closest to break-even at −₹1.77 per night order, followed by Mumbai at −₹9.41. Hyderabad and Gurugram were −₹52.14 and −₹50.65. Test Bengaluru first and review coverage and rider utilization in the higher-loss cities.

At observed variable contribution and a constant footprint, break-even requires 42,308 night orders versus 29,343 observed. This is a sensitivity, not a forecast. Free delivery increased night orders per assigned user by 14.85%, with a 95% user-bootstrap interval of 9.99% to 19.75%. Night conversion showed no clear difference. Exploratory night contribution per assigned user fell ₹12.48. The effect declined across the observed weeks, but the mechanism is unknown.

Measure store opening histories, confirm refund accounting and test targeted pricing with contribution, on-time delivery and refund guardrails. Check spillovers and service capacity before extrapolating to a broad rollout.

## Submission handling

The package includes source code, aggregate results, PBIP definitions and design previews. It excludes raw and cleaned record-level personal data. Keep the original local workspace available for reproduction and use the source-root relinking script if it moves. Review organizer requirements before distributing source data or relying on PBIP acceptance. No external design or presentation was created during Stage 8H.
