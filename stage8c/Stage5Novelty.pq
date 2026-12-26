let
    J = Json.Document(File.Contents(pRoot & "/stage5/novelty_tests.json")),
    T = Table.FromRecords({J}),
    R = Table.TransformColumnTypes(T,{
        {"slope_difference_orders_per_user_per_week",type number},{"slope_ci_low",type number},
        {"slope_ci_high",type number},{"slope_p",type number},{"early_lift_pct",type number},
        {"late_lift_pct",type number},{"late_minus_early_lift_percentage_points",type number},
        {"change_ci_low",type number},{"change_ci_high",type number},{"change_p",type number},
        {"late_order_difference",type number},{"late_difference_ci_low",type number},
        {"late_difference_ci_high",type number},{"late_difference_p",type number},
        {"late_lift_ci_low",type number},{"late_lift_ci_high",type number}},"en-US")
in R
