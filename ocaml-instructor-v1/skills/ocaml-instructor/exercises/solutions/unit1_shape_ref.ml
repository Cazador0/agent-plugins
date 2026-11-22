type params = string
type error = { code : int; message : string }
type outcome = Result of string | Failed of error
type request = { id : string; meth : string; params : params option }
type notification = { meth : string; params : params option }
type response = { id : string; outcome : outcome }
type message = Request of request | Notification of notification | Response of response

let m1 = Request { id = "1"; meth = "tools/list"; params = None }
let m2 = Request { id = "2"; meth = "tools/call"; params = Some {|{"name":"grep"}|} }
let m3 = Notification { meth = "notifications/cancelled"; params = None }
let m4 = Response { id = "1"; outcome = Result "[]" }
let m5 = Response { id = "2"; outcome = Failed { code = -32601; message = "Method not found" } }

let describe = function
  | Request r -> "request " ^ r.id ^ " " ^ r.meth
  | Notification n -> "notify " ^ n.meth
  | Response { id; outcome = Result s } -> "response " ^ id ^ " ok " ^ s
  | Response { id; outcome = Failed e } -> "response " ^ id ^ " err " ^ string_of_int e.code
let () = List.iter (fun m -> print_endline (describe m)) [m1;m2;m3;m4;m5]
