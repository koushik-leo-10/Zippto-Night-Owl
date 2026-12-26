let
    T = fnCsv("stage4/store_night_calendar.csv",{{"store_id",type text},{"city",type text},
        {"service_date",type date},{"orders",Int64.Type},{"fixed_cost_inr",Currency.Type},{"zero_order",type logical}})
in fnKey(T,{"store_id","service_date"})
