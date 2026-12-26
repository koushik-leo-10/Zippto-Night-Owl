let
    T = fnCsv("stage5/statistical_results.csv",{{"metric",type text},{"unit",type text},
        {"treatment",type number},{"control",type number},{"difference",type number},
        {"difference_ci_low",type number},{"difference_ci_high",type number},{"lift_pct",type number},
        {"lift_ci_low",type number},{"lift_ci_high",type number},{"p_value",type number},{"test",type text},
        {"holm_p",type number},{"significant_holm_05",type logical},{"family",type text}})
in fnKey(T,{"metric"})
