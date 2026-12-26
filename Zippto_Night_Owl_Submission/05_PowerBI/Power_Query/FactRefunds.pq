let
    T = fnKey(fnCsv("stage2/processed/refunds.csv",{
        {"order_id",type text},{"customer_id",type text},{"store_id",type text},{"rider_id",type text},
        {"city",type text},{"created_at_ist",type text},{"source_system",type text},{"status",type text},
        {"gmv",Currency.Type},{"discount",Currency.Type},{"delivery_fee",Currency.Type},{"promo_code",type text},
        {"promised_minutes",Int64.Type},{"delivered_minutes",Int64.Type},{"order_period",type text},
        {"is_since_launch",type logical},{"original_order_id",type text},
        {"original_order_created_at_ist",type text},{"original_order_period",type text},
        {"original_order_since_launch",type logical},{"original_order_city",type text}}),{"order_id"}),
    Local = Table.AddColumn(T,"OriginalDateTimeIST",each fnIst([original_order_created_at_ist]),type datetime),
    Date = Table.AddColumn(Local,"OriginalOrderDate",each Date.From([OriginalDateTimeIST]),type date),
    Hour = Table.AddColumn(Date,"OriginalOrderHour",each Time.Hour(Time.From([OriginalDateTimeIST])),Int64.Type),
    Check = if Table.RowCount(Table.SelectRows(Hour,each [status]<>"REFUNDED" or [gmv]>=0 or
        [original_order_period]<>(if [OriginalOrderHour]<4 then "Night" else "Day") or
        [original_order_since_launch]<>([OriginalDateTimeIST]>=#datetime(2026,9,28,0,0,0))))>0
        then error "Refund attribution mismatch" else Hour,
    A = Table.NestedJoin(Check,{"customer_id"},FactAssignment,{"customer_id"},"Assignment",JoinKind.LeftOuter),
    R = Table.ExpandTableColumn(A,"Assignment",{"experiment_group"},{"experiment_group"}),
    Result = if Table.RowCount(Table.SelectRows(R,each [experiment_group]=null))>0
        then error "Refund without assignment" else R
in Result
