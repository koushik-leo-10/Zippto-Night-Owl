let
    Night = Table.SelectRows(FactOrders,each [is_since_launch]=true and [order_period]="Night"),
    Counts = Table.Group(Night,{"store_id","OrderDate","OrderHour"},{{"HourOrders",each Table.RowCount(_),Int64.Type}}),
    Base = Table.AddColumn(FactStoreNightCost,"OrderHour",each {0..3},type list),
    Hours = Table.ExpandListColumn(Base,"OrderHour"),
    Typed = Table.TransformColumnTypes(Hours,{{"OrderHour",Int64.Type}}),
    J = Table.NestedJoin(Typed,{"store_id","ServiceDate","OrderHour"},Counts,{"store_id","OrderDate","OrderHour"},"Counts",JoinKind.LeftOuter),
    E = Table.ExpandTableColumn(J,"Counts",{"HourOrders"}),
    N = Table.ReplaceValue(E,null,0,Replacer.ReplaceValue,{"HourOrders"}),
    A = Table.AddColumn(N,"AllocatedFixedCostINR",each if [NightOrders]=0 then [FixedCostINR]/4
        else [FixedCostINR]*[HourOrders]/[NightOrders],type number),
    R = Table.RemoveColumns(A,{"FixedCostINR"})
in fnKey(R,{"store_id","ServiceDate","OrderHour"})
