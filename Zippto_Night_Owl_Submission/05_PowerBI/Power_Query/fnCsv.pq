(relativePath as text, types as list) as table =>
let
    Source = Csv.Document(fnLoadBinary(relativePath),
        [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    CleanHeaders = Table.TransformColumnNames(Headers, each Text.TrimStart(_, Character.FromNumber(65279))),
    Typed = Table.TransformColumnTypes(CleanHeaders, types, "en-US")
in Typed
