let
    T = fnCsv("stage5/weekly_contrasts.csv",{{"week",Int64.Type},{"night_order_difference",type number},
        {"difference_ci_low",type number},{"difference_ci_high",type number},{"lift_pct",type number},
        {"lift_ci_low",type number},{"lift_ci_high",type number},{"night_order_p",type number},
        {"conversion_difference",type number},{"conversion_diff_ci_low",type number},
        {"conversion_diff_ci_high",type number},{"conversion_p",type number},{"night_order_holm_p",type number}})
in fnKey(T,{"week"})
