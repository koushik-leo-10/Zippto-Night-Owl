let
    T = fnCsv("stage2/processed/customers.csv",
        {{"customer_id",type text},{"city",type text},{"signup_date",type date}})
in fnKey(T,{"customer_id"})
