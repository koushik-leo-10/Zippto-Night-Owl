let
    T = fnCsv("stage2/processed/city_mapping.csv",{{"raw_city",type text},{"standard_city",type text}})
in fnKey(T,{"raw_city"})
