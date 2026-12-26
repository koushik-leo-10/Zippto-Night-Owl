let
    T = fnKey(fnCsv("stage2/processed/orders.csv",{
        {"order_id",type text},{"customer_id",type text},{"store_id",type text},{"rider_id",type text},
        {"city",type text},{"created_at_ist",type text},{"source_system",type text},{"status",type text},
        {"gmv",Currency.Type},{"discount",Currency.Type},{"delivery_fee",Currency.Type},{"promo_code",type text},
        {"promised_minutes",Int64.Type},{"delivered_minutes",Int64.Type},{"order_period",type text},
        {"is_since_launch",type logical}}),{"order_id"}),
    Status = if Table.RowCount(Table.SelectRows(T,each [status]<>"DELIVERED"))>0
        then error "Unexpected non-delivered row in cleaned orders" else T,
    Local = Table.AddColumn(Status,"OrderDateTimeIST",each fnIst([created_at_ist]),type datetime),
    Date = Table.AddColumn(Local,"OrderDate",each Date.From([OrderDateTimeIST]),type date),
    Time = Table.AddColumn(Date,"OrderTime",each Time.From([OrderDateTimeIST]),type time),
    Hour = Table.AddColumn(Time,"OrderHour",each Time.Hour([OrderTime]),Int64.Type),
    Period = Table.AddColumn(Hour,"PeriodCheck",each if [OrderHour]<4 then "Night" else "Day",type text),
    Launch = Table.AddColumn(Period,"LaunchCheck",each [OrderDateTimeIST]>=#datetime(2026,9,28,0,0,0),type logical),
    Check = if Table.RowCount(Table.SelectRows(Launch,each [PeriodCheck]<>[order_period] or
        [LaunchCheck]<>[is_since_launch]))>0 then error "Order classification mismatch" else Launch,
    A = Table.NestedJoin(Check,{"customer_id"},FactAssignment,{"customer_id"},"Assignment",JoinKind.LeftOuter),
    Group = Table.ExpandTableColumn(A,"Assignment",{"experiment_group"},{"experiment_group"}),
    H = Table.NestedJoin(Group,{"OrderHour"},CostRiderByHour,{"hour"},"HourlyCost",JoinKind.LeftOuter),
    Cost = Table.ExpandTableColumn(H,"HourlyCost",{"rider_cost_per_order"},{"RiderCostPerOrder"}),
    Result = if Table.RowCount(Table.SelectRows(Cost,each [experiment_group]=null or [RiderCostPerOrder]=null))>0
        then error "Missing assignment or hourly cost" else Table.RemoveColumns(Cost,{"PeriodCheck","LaunchCheck"})
in Result
