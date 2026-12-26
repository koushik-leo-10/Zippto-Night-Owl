let
    Start = Date.StartOfWeek(List.Min(FactOrders[OrderDate]),Day.Monday),
    End = Date.EndOfWeek(List.Max(FactOrders[OrderDate]),Day.Monday),
    Dates = Table.FromList(List.Dates(Start,Duration.Days(End-Start)+1,#duration(1,0,0,0)),
        Splitter.SplitByNothing(),{"Date"}),
    Typed = Table.TransformColumnTypes(Dates,{{"Date",type date}}),
    Week = Table.AddColumn(Typed,"WeekStart",each Date.StartOfWeek([Date],Day.Monday),type date),
    Index = Table.AddColumn(Week,"WeekSinceLaunch",each Number.RoundDown(Duration.Days([Date]-#date(2026,9,28))/7)+1,Int64.Type),
    Launch = Table.AddColumn(Index,"IsSinceLaunch",each [Date]>=#date(2026,9,28),type logical)
in fnKey(Launch,{"Date"})
