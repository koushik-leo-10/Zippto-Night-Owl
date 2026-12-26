let
    T = fnKey(fnCsv("stage2/processed/experiment_assignment.csv",
        {{"customer_id",type text},{"experiment_group",type text},{"assigned_at",type date}}),{"customer_id"}),
    J = Table.NestedJoin(T,{"customer_id"},DimCustomer,{"customer_id"},"Customer",JoinKind.LeftOuter),
    R = Table.ExpandTableColumn(J,"Customer",{"city"},{"City"}),
    Checked = if Table.RowCount(Table.SelectRows(R,each [City]=null))>0
        then error "Assignment without customer" else R
in Checked
