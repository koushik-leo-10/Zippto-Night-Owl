let
    T = fnCsv("stage2/audit/row_flow.csv",{{"step",type text},{"before",Int64.Type},
        {"removed_or_routed",Int64.Type},{"after",Int64.Type}})
in fnKey(T,{"step"})
