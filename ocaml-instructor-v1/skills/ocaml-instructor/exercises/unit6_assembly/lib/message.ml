type request = { id : string; meth : string; params : string option }
type notification = { meth : string; params : string option }

type outcome =
  | Result of string
  | Error of { code : int; message : string }

type response = { id : string; outcome : outcome }

type t =
  | Request of request
  | Notification of notification
  | Response of response

let kind = function
  | Request _ -> "request"
  | Notification _ -> "notification"
  | Response _ -> "response"

let expects_reply = function Request _ -> true | Notification _ | Response _ -> false

let reply_to msg outcome =
  match msg with
  | Request r -> Ok { id = r.id; outcome }
  | Notification n -> Error ("notifications are never replied to: " ^ n.meth)
  | Response r -> Error ("cannot reply to a response: " ^ r.id)
