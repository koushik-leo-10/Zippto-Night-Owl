(v as text, sourceSystem as text) as datetime =>
let
    result = if sourceSystem="legacy_pos" and Text.EndsWith(v,"Z") then
        DateTimeZone.RemoveZone(DateTimeZone.SwitchZone(DateTimeZone.FromText(v),5,30))
    else if sourceSystem="app" then
        DateTime.FromText(v,[Format="yyyy-MM-dd HH:mm:ss",Culture="en-US"])
    else error "Unexpected source or timestamp format"
in result
