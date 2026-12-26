let
    T = fnKey(fnCsv("stage2/processed/cost_rider_by_hour.csv",
        {{"hour",Int64.Type},{"rider_cost_per_order",Currency.Type}}),{"hour"})
in if List.Sort(T[hour])<>{0..23} then error "Expected all 24 hours" else T
