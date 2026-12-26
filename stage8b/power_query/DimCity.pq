let
    T = Table.Distinct(Table.SelectColumns(CityMapping,{"standard_city"})),
    R = Table.RenameColumns(T,{{"standard_city","City"}})
in fnKey(R,{"City"})
