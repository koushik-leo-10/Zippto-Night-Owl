# Experiment review

The analysis follows user-level assignment and includes all 42,000 assigned users. The files do not establish the randomization mechanism independently. The stated design is a 50:50 randomized assignment. Control has 20,902 users and free delivery has 21,098. Sample-ratio p = 0.338879 and city balance p = 0.492489. Pre-launch activity and tenure have small standardized differences and small unadjusted p-values. Balance is descriptive and cannot prove randomization.

Night conversion is 4,542 / 21,098 = 21.5281% in treatment and 4,426 / 20,902 = 21.1750% in control. The difference is 0.3531 percentage points, nominal 95% CI −0.4307 to 1.1369, two-proportion p = 0.3773. There is no clear conversion difference.

Night orders per assigned user are 0.746706 versus 0.650129. Difference 0.096577, 95% user-bootstrap CI 0.066820 to 0.125773. Lift is 14.854998%, CI 9.990612% to 19.753496%, Holm-adjusted p = 1.49488e-9. Total orders per user increased by 0.129207. Total contribution per user differed by −₹7.465030, nominal CI −₹13.532230 to −₹1.231978, Holm p = 0.122115. This does not pass the adjusted 0.05 threshold. The exploratory night contribution difference is −₹12.477387, CI −₹14.155448 to −₹10.799325.

Stage 5 uses 2,000 within-arm user bootstrap resamples with a fixed seed for intervals, Welch tests for user means, influence functions for ratios and a two-proportion z test for conversion. Ten primary p-values receive Holm correction. Intervals are nominal and are not multiplicity-adjusted. Common fixed cost is allocated equally per assigned user. Shared capacity and spillovers limit extrapolation to full rollout.

Weeks 1–4 lift was 22.3723% and weeks 5–8 lift was 7.4595%. Change −14.9128 percentage points, CI −20.2161 to −9.6095, exploratory p = 3.5780e-8. This supports a declining effect over the observed period without identifying a novelty mechanism or long-term persistence. See Stage 5 statistical_results.csv, novelty_tests.json and balance_report.md.
