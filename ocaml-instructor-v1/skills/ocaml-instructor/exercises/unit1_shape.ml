(* ═══════════════════════════════════════════════════════════════════════
   UNIT 1 · SHAPE          Case: a protocol wire format (JSON-RPC / MCP)
   ═══════════════════════════════════════════════════════════════════════

   THE SPEC. Three kinds of message travel over one connection.

     REQUEST       has an id, and a method name, and optional params.
                   The peer must eventually reply to it.

     NOTIFICATION  has a method name and optional params, and NO id.
                   The peer must never reply to it.

     RESPONSE      has the id of the request it answers, and carries
                   EITHER a result OR an error — never both, never neither.
                   An error has a numeric code and a message.

   The last rule is the interesting one. Real implementations state it in
   prose and enforce it with review comments and runtime asserts.

   ───────────────────────────────────────────────────────────────────────
   YOUR TASK
     Define `type message` (plus any helper types) below.

   DONE WHEN
     1. `ocaml unit1_shape.ml` runs clean, and
     2. m1..m4 below are all constructible, and
     3. every line in the ILLEGAL block fails to compile when you uncomment
        it — and you can say which rule each one violates.

   Don't look anything up. Write what you'd naturally reach for. If a rule
   feels awkward to encode, that awkwardness is the lesson — note it.
   ═══════════════════════════════════════════════════════════════════════ *)


(* ---- 1. YOUR TYPE(S) HERE ------------------------------------------- *)

(* type message = ... *)


(* ---- 2. THESE FOUR MUST BUILD --------------------------------------- *)
(* Fill in the right-hand sides using your constructors. *)

(* a request, id "1", method "tools/list", no params *)
(* let m1 : message = *)

(* a request, id "2", method "tools/call", params {"name":"grep"} *)
(* let m2 : message = *)

(* a notification, method "notifications/cancelled", no params *)
(* let m3 : message = *)

(* a response to id "1" carrying the result "[]" *)
(* let m4 : message = *)

(* a response to id "2" carrying error code -32601, "Method not found" *)
(* let m5 : message = *)


(* ---- 3. ILLEGAL — uncomment one at a time. Each MUST be rejected. ---- *)

(* i. a response carrying BOTH a result and an error                     *)
(* ii. a response carrying NEITHER                                       *)
(* iii. a notification with an id                                        *)


(* ---- 4. proof of life ------------------------------------------------ *)
let () = print_endline "unit1: compiles"
