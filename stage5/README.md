# Stage 5 — Free delivery experiment

## Recommendation

Do not roll out free night delivery broadly on this evidence. Assignment increased night orders per user, but night contribution per assigned user fell. Consider a targeted follow-up test of a minimum basket or a partial fee, with contribution per assigned user as the primary decision metric. Monitor service quality and demand as guardrails.

## Design and balance

The analysis uses all 42,000 assigned customers from 28 September through 22 November 2026 IST. Treatment has 21,098 users and control has 20,902. A 50:50 allocation is assumed for the sample-ratio check, which gives p = 0.339. City distribution has chi-square p = 0.492.

The groups are similar on observed baseline ordering frequency and GMV. Treatment and control averaged 3.408 and 3.414 pre-launch orders per assigned user and ₹1,961.78 and ₹1,972.91 gross GMV. Pre-launch activity and signup tenure show small standardized differences of 0.031 and −0.026, with unadjusted p-values of 0.0017 and 0.0088. These differences are worth noting despite their small size. City, signup date and pre-launch ordering history are the available baseline characteristics. There were no pre-launch night orders in this dataset.

The files do not establish the randomization mechanism or independence on their own. The analysis relies on the stated user-level random assignment. Balance checks cannot prove randomization.

## Results

Free delivery produced 0.746706 night orders per assigned user versus 0.650129 in control. The difference is 0.096577 with a 95% CI of 0.066820 to 0.125773. Lift is 14.855% and the Welch p-value is 1.66e−10. Night conversion is 21.528% versus 21.175%, a difference of 0.353 percentage points with a 95% CI of −0.431 to 1.137 points. Its p-value is 0.377.

Total orders per user increased by 0.129207. The share of assigned users with at least two orders was 75.571% versus 75.462%, with no clear difference. Orders per active purchaser increased from 4.551342 to 4.693624. This last comparison conditions on post-assignment activity and is descriptive.

Contribution per assigned user was ₹315.30 versus ₹322.77. The difference of −₹7.47 has a nominal 95% CI of −₹13.53 to −₹1.23 and p = 0.0204. The Holm-adjusted p-value across the ten primary metrics is 0.122. Contribution per order fell by ₹4.22, with Holm-adjusted p < 0.001. Night-only contribution per assigned user fell by ₹12.48, with an exploratory 95% CI of −₹14.16 to −₹10.80. Night delivery fees averaged ₹0 in treatment and ₹25 in control.

## Novelty

Night-order lift was 22.37% in weeks 1–4 and 7.46% in weeks 5–8. The change was −14.91 percentage points, with a 95% CI of −20.22 to −9.61 and p = 3.58e−8. The late-period difference remained positive at 0.024446 orders per user, with a 95% CI of 0.008000 to 0.040893. Week 8 alone showed essentially no lift. This supports a declining effect over the observed period, consistent with novelty fading. It does not identify the mechanism or establish persistence beyond week 8.

## Methods

The primary analysis follows assignment and includes users with zero orders. Orders are delivered orders since launch. GMV is gross merchandise value. Revenue follows the Stage 4 cost-sheet formula of 22% of GMV after discounts plus delivery fees. Refund reversals are excluded from base revenue because the cost sheet does not specify them. Contribution subtracts rider, packaging and fixed night-store costs.

For experiment comparisons, the common fixed calendar cost is allocated equally across all assigned users. This reconciles to the full Stage 4 margin and leaves the treatment-control difference in margin per user unchanged by fixed cost. Per-order margin depends on this allocation convention. Shared store capacity and spillovers can limit interpretation of an individual assignment effect and extrapolation to full rollout.

Conversion uses a pooled two-proportion z test and an unpooled normal difference interval. Other user means use Welch tests. Ratio metrics use user-level influence functions for Welch-style tests. Percentile confidence intervals use 2,000 within-arm user resamples with a fixed seed. Resampling users preserves zero activity and within-user dependence. The ratio metrics divide aggregate numerators by aggregate denominators. Their order denominators are intrinsic to AOV and margin per order. The supplementary active-purchaser frequency is conditional on a post-assignment outcome.

The ten primary outcome p-values receive a Holm adjustment. The intervals are nominal 95% intervals and are not multiplicity-adjusted. Weekly contrasts and trend tests are exploratory. Weekly night-order p-values have a separate Holm adjustment. Trend tests use each user's eight-week history to account for repeated observations. The early-versus-late lift contrast uses user-level influence functions.

## Files and reproduction

Run from the workspace root with Pandas, NumPy, SciPy and Matplotlib installed.

```powershell
python stage5_run.py
python stage5_make_notebook.py
```

The Stage 4 store-night calendar and total margin file must exist. The runner reconciles the experiment's total margin to Stage 4 and night-order counts to Stage 3.

- `experiment_analysis.ipynb` contains the executed analysis.
- `statistical_results.csv` and `confidence_intervals.csv` contain outcome estimates and intervals.
- `balance.csv`, `city_balance.csv` and `randomization.json` contain balance checks.
- `dashboard_groups.csv` and `dashboard_weekly.csv` contain group-level dashboard data.
- `weekly_contrasts.csv`, `novelty_tests.json` and `weekly_novelty.png` contain time-effect results.
- `night_economics_test.json` contains the exploratory night-margin comparison.
