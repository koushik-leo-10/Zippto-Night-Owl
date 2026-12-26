(t as table, keys as list) as table =>
let
    IsMissing = (r as record) as logical =>
        List.AnyTrue(List.Transform(keys, (k) =>
            let v = Record.Field(r,k) in v = null or (Value.Is(v,type text) and Text.Trim(v)=""))),
    Nulls = Table.SelectRows(t,IsMissing),
    Unique = Table.RowCount(Table.Distinct(Table.SelectColumns(t,keys))),
    Result = if Table.RowCount(Nulls)>0 or Unique<>Table.RowCount(t)
        then error Error.Record("Invalid key", "Null or duplicate key", keys) else t
in Result
