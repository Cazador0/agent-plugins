(** The three message kinds of a JSON-RPC-style protocol, as types.

    The wire spec says, in prose: a request has an id and expects a reply;
    a notification has no id and must never be replied to; a response
    carries a result or an error, never both and never neither.

    Here it is said in types instead, so the illegal states cannot be
    written down at all. *)

type request = { id : string; meth : string; params : string option }
type notification = { meth : string; params : string option }

type outcome =
  | Result of string
  | Error of { code : int; message : string }
      (** Exactly two shapes. "Both" and "neither" are not expressible. *)

type response = { id : string; outcome : outcome }

type t =
  | Request of request
  | Notification of notification
  | Response of response

val kind : t -> string
(** ["request"], ["notification"] or ["response"]. For logging. *)

val expects_reply : t -> bool
(** [true] only for [Request]. *)

val reply_to : t -> outcome -> (response, string) result
(** Build the response to [t]. Fails for anything that is not a request —
    replying to a notification is the bug this protocol is most prone to,
    so it is a value you have to handle, not a comment. *)
