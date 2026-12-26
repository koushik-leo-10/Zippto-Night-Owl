# Experiment calculations

## Population

The analysis uses the Stage 8B FactAssignment table, with one row per assigned user. The 21,098 free-delivery and 20,902 control users include 4,420 users without a launch-period order. Orders are joined to the assigned arm in Power Query. Date and time filter outcomes, while assignment counts retain the assigned population. City means customer home city for assignment; the source audit found no order/home-city mismatches.

The experiment scope guard rejects store and rider filters. Experiment contribution per user also rejects time-of-day filters. A date selection with no launch dates returns blank. Use dimension slicers only. Comparing arms removes the experiment-group filter, while retaining supported city and date filters.

## Metrics

Night conversion is the fraction of assigned users with at least one selected night order. Night orders per assigned user includes zeros. Relative lift is (treatment minus control) divided by the absolute control rate. Zero denominators return blank.

Gross GMV per assigned user uses delivered GMV. The Stage 5 contribution method allocates the common fixed footprint equally over all assigned users. The global cost for the selected dates is divided by the global assignment count, including users with no orders. This differs from Stage 4's store-night order allocation. The measure deliberately does not use an operational margin filtered by experiment group.

## Tests and intervals

Conversion uses a two-sided pooled two-proportion z test. Its 95% difference interval uses the unpooled sample-variance standard error, with n-1 denominators for the Bernoulli variances. This matches the Stage 5 user-level sample variance. The normal critical value is 1.959963984540054. The z test is an unadjusted test and requires sufficiently large samples.

For order and financial outcomes, Stage 5 uses user-level Welch tests and 2,000 user-level bootstrap resamples for intervals. Ratio metrics use influence-function standard errors for the p-value. The saved Stage 5 outputs also provide Holm-adjusted p-values for the ten primary metrics. The DAX library reads those validated full-experiment intervals and p-values rather than pretending to recompute the bootstrap for arbitrary filters.

Reference statistics are suppressed when a date, city, time, store, rider or customer dimension is directly filtered. They describe the full experiment only. The experiment-group filter is ignored for comparison statistics. Weekly reference intervals use the disconnected Stage5WeeklyContrasts week, while point estimates can be recomputed by DimDate week. Fresh subgroup inference requires a new user-level analysis and validation.

## Interpretation

The full experiment had a 14.854997818945% lift in night orders per assigned user. The Stage 5 95% bootstrap lift interval is 9.9906% to 19.7535%, and the Holm-adjusted p-value is about 1.49e-9. Night conversion was 21.5281% versus 21.1750%, with an unadjusted p-value of 0.3773.

Total contribution per assigned user was ₹315.30 for treatment and ₹322.77 for control. Its nominal p-value was 0.0204, with Holm-adjusted p 0.1221. The separate exploratory night contribution difference was −₹12.48 per assigned user under the common-cost allocation.

Lift fell from 22.3723% in weeks 1–4 to 7.4595% in weeks 5–8. The saved paired user-influence comparison gives a change of −14.9128 percentage points, 95% CI −20.2161 to −9.6095, p approximately 3.58e-8. This supports a decline over the observed window without establishing the behavioral mechanism.

Assignment supports comparison of the assigned groups under the observed operating conditions. Shared capacity, multiple comparisons and the eight-week observation window limit broader conclusions. See stage5_run.py, stage5/statistical_results.csv, stage5/dashboard_weekly.csv, stage5/weekly_contrasts.csv and stage5/novelty_tests.json.

