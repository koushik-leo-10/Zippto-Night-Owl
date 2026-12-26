let
    T = fnCsv("stage2/processed/stores.csv",
        {{"store_id",type text},{"city",type text},{"night_enabled",type logical}})
in fnKey(T,{"store_id"})
