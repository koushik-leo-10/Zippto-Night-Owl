(v as nullable text) as datetime =>
let
    s = if v=null then error "Missing IST timestamp" else v,
    valid = Text.Length(s)>=20 and List.Contains({"+0530","+05:30"},Text.Range(s,19)) and Text.Middle(s,10,1)="T",
    result = if valid then DateTime.FromText(Text.Start(s,19),
        [Format="yyyy-MM-dd'T'HH:mm:ss",Culture="en-US"])
        else error "Expected cleaned IST timestamp with +0530 or +05:30"
in result
