let
    T = Table.FromList({0..23},Splitter.SplitByNothing(),{"Hour"}),
    Typed = Table.TransformColumnTypes(T,{{"Hour",Int64.Type}}),
    Band = Table.AddColumn(Typed,"HourBand",each
        let h=Number.IntegerDivide([Hour],4)*4 in
        Text.PadStart(Text.From(h),2,"0") & "-" & Text.PadStart(Text.From(h+3),2,"0"),type text),
    Period = Table.AddColumn(Band,"Period",each if [Hour]<4 then "Night" else "Day",type text)
in fnKey(Period,{"Hour"})
