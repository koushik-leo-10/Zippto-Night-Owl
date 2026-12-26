let
    J = Json.Document(File.Contents(pRoot & "/stage2/processed/cost_sheet.json")),
    T = #table({"gross_margin_on_goods","packaging_cost_per_order","night_store_cost_per_store_per_night_inr"},
        {{J[gross_margin_on_goods],J[packaging_cost_per_order],J[night_store_cost_per_store_per_night_inr]}}),
    R = Table.TransformColumnTypes(T,{{"gross_margin_on_goods",type number},
        {"packaging_cost_per_order",Currency.Type},{"night_store_cost_per_store_per_night_inr",Currency.Type}},"en-US")
in R
