let
    Stores = Table.SelectColumns(Table.SelectRows(DimStore,each [night_enabled]=true),{"store_id","city"}),
    LastDate = List.Max(FactOrders[OrderDate]),
    Dates = Table.FromList(List.Dates(#date(2026,9,28),Duration.Days(LastDate-#date(2026,9,28))+1,
        #duration(1,0,0,0)),Splitter.SplitByNothing(),{"ServiceDate"}),
    Typed = Table.TransformColumnTypes(Dates,{{"ServiceDate",type date}}),
    Cross = Table.ExpandTableColumn(Table.AddColumn(Stores,"Dates",each Typed),"Dates",{"ServiceDate"}),
    Night = Table.SelectRows(FactOrders,each [is_since_launch]=true and [order_period]="Night"),
    Counts = Table.Group(Night,{"store_id","OrderDate"},{{"NightOrders",each Table.RowCount(_),Int64.Type}}),
    J = Table.NestedJoin(Cross,{"store_id","ServiceDate"},Counts,{"store_id","OrderDate"},"Counts",JoinKind.LeftOuter),
    E = Table.ExpandTableColumn(J,"Counts",{"NightOrders"}),
    N = Table.ReplaceValue(E,null,0,Replacer.ReplaceValue,{"NightOrders"}),
    C = Table.AddColumn(N,"FixedCostINR",each CostConfig{0}[night_store_cost_per_store_per_night_inr],Currency.Type),
    Z = Table.AddColumn(C,"ZeroOrder",each [NightOrders]=0,type logical)
in fnKey(Z,{"store_id","ServiceDate"})
