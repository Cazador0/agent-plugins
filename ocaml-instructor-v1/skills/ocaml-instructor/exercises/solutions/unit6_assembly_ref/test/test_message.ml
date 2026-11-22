(* ====================================================================
   test_message.ml  —  the house test harness.  stdlib only.
   ====================================================================

   Copy `check` and the exit convention into any new test file. There is
   nothing else to it: `dune runtest` builds this executable, runs it, and
   treats a non-zero exit status as a failure. alcotest gives you nicer
   output and test selection; it does not give you anything you need
   before you have thirty tests.
   ==================================================================== *)

let failures = ref 0

let check name cond =
  if not cond then begin
    incr failures;
    Printf.printf "  FAIL  %s\n" name
  end

let done_ label =
  if !failures = 0 then Printf.printf "%s: ok\n" label
  else begin
    Printf.printf "%s: %d failure(s)\n" label !failures;
    exit 1
  end

(* -------------------------------------------------------------------- *)

open Mcp.Message
(* Note the `Mcp.` — `message.ml` lives in `(library (name mcp))`, so it
   is `Mcp.Message` out here, never `Message`. *)

let req = Request { id = "1"; meth = "tools/list"; params = None }
let note = Notification { meth = "notifications/initialized"; params = None }
let resp = Response { id = "1"; outcome = Result "[]" }

let () =
  check "kind of a request" (kind req = "request");
  check "kind of a notification" (kind note = "notification");
  check "kind of a response" (kind resp = "response");

  check "a request expects a reply" (expects_reply req);
  check "a notification does not" (not (expects_reply note));
  check "a response does not" (not (expects_reply resp));

  check "reply to a request carries its id"
    (match reply_to req (Result "[]") with
     | Ok { id = "1"; outcome = Result "[]" } -> true
     | _ -> false);

  check "replying to a notification is an error"
    (match reply_to note (Result "[]") with Error _ -> true | Ok _ -> false);

  check "replying to a response is an error"
    (match reply_to resp (Result "[]") with Error _ -> true | Ok _ -> false);

  done_ "message"
