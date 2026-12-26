let
    T = fnCsv("stage3/final_metrics.csv",{{"q_no",Int64.Type},{"metric",type text},{"segment",type text},
        {"exact_value_fraction",type text},{"decimal_value_12dp",type number},{"unit",type text}})
in fnKey(T,{"q_no","metric","segment"})
