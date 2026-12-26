let
    T = fnCsv("stage2/processed/riders.csv",{{"rider_id",type text},{"city",type text}})
in fnKey(T,{"rider_id"})
