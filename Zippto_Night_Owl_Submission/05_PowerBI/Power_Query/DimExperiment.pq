let
    T = Table.Distinct(Table.SelectColumns(FactAssignment,{"experiment_group"}))
in fnKey(T,{"experiment_group"})
