let
    T = fnCsv("stage5/dashboard_weekly.csv",{{"week",Int64.Type},{"arm",type text},
        {"assigned_users",Int64.Type},{"night_orders",Int64.Type},{"night_orders_per_user",type number},
        {"night_converters",Int64.Type},{"night_conversion",type number},{"contribution_per_user",type number},
        {"night_contribution_per_user",type number},{"conversion_ci_low",type number},
        {"conversion_ci_high",type number},{"orders_se",type number},{"margin_se",type number}})
in fnKey(T,{"week","arm"})
