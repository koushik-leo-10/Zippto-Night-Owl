let
    Missing = (a as table, ak as list, b as table, bk as list) as number =>
        Table.RowCount(Table.NestedJoin(a,ak,b,bk,"Match",JoinKind.LeftAnti)),
    CalendarKeys = Table.SelectColumns(FactStoreNightCost,{"store_id","ServiceDate"}),
    RefKeys = Table.SelectColumns(Stage4CalendarReference,{"store_id","service_date"}),
    CalJoin = Table.NestedJoin(FactStoreNightCost,{"store_id","ServiceDate"},Stage4CalendarReference,
        {"store_id","service_date"},"Reference",JoinKind.Inner),
    CalExpand = Table.ExpandTableColumn(CalJoin,"Reference",{"orders","fixed_cost_inr"},{"RefOrders","RefCost"}),
    CalErrors = Table.RowCount(Table.SelectRows(CalExpand,each [NightOrders]<>[RefOrders] or [FixedCostINR]<>[RefCost])),
    RefundLinks = Missing(FactRefunds,{"original_order_id"},FactOrders,{"order_id"}),
    CostDiff = Number.Abs(List.Sum(FactFixedCostAllocation[AllocatedFixedCostINR])-List.Sum(FactStoreNightCost[FixedCostINR])),
    LaunchOrders = Table.SelectRows(FactOrders,each [is_since_launch]=true),
    ZeroUsers = Missing(FactAssignment,{"customer_id"},LaunchOrders,{"customer_id"}),
    CriticalNulls = Table.RowCount(Table.SelectRows(FactOrders,each [gmv]=null or [discount]=null or
        [delivery_fee]=null or [promised_minutes]=null or [delivered_minutes]=null)),
    Checks = #table({"Check","Expected","Actual"},{
        {"Orders",316981,Table.RowCount(FactOrders)},
        {"Launch orders",173726,Table.RowCount(Table.SelectRows(FactOrders,each [is_since_launch]))},
        {"Refunds",10005,Table.RowCount(FactRefunds)},
        {"Assigned users",42000,Table.RowCount(FactAssignment)},
        {"Order customer FK",0,Missing(FactOrders,{"customer_id"},DimCustomer,{"customer_id"})},
        {"Order store FK",0,Missing(FactOrders,{"store_id"},DimStore,{"store_id"})},
        {"Order rider FK",0,Missing(FactOrders,{"rider_id"},DimRider,{"rider_id"})},
        {"Order city FK",0,Missing(FactOrders,{"city"},DimCity,{"City"})},
        {"Refund original FK",0,RefundLinks},
        {"Refund customer FK",0,Missing(FactRefunds,{"customer_id"},DimCustomer,{"customer_id"})},
        {"Refund store FK",0,Missing(FactRefunds,{"store_id"},DimStore,{"store_id"})},
        {"Refund rider FK",0,Missing(FactRefunds,{"rider_id"},DimRider,{"rider_id"})},
        {"Assignment customer FK",0,Missing(FactAssignment,{"customer_id"},DimCustomer,{"customer_id"})},
        {"Critical order null rows",0,CriticalNulls},
        {"Assigned users with zero launch orders",4420,ZeroUsers},
        {"Calendar missing vs Stage 4",0,Missing(RefKeys,{"store_id","service_date"},CalendarKeys,{"store_id","ServiceDate"})},
        {"Calendar extra vs Stage 4",0,Missing(CalendarKeys,{"store_id","ServiceDate"},RefKeys,{"store_id","service_date"})},
        {"Calendar count or cost mismatches",0,CalErrors},
        {"Fixed allocation difference INR",0,CostDiff}
    }),
    Status = Table.AddColumn(Checks,"Status",each if Number.Abs([Actual]-[Expected])<0.00001 then "PASS" else "REVIEW",type text)
in Status
