(* ═══════════════════════════════════════════════════════════════════════
   UNIT 5 · FAILURE     Case: when the error path is money
                              (Tezos — protocol logic, run on every node)
   ═══════════════════════════════════════════════════════════════════════

   THE SITUATION.  A ledger module.  It works, its checks are green, and
   every one of its operations can fail in three genuinely different ways:
   the account is not there, the money is not there, or the request is a
   replay of one already applied.  All three are exceptions.  Read
   `module type LEDGER` below and notice what it does NOT tell you: no
   `val` in it mentions failure at all.  The compiler cannot help a
   caller here; only code review can, and code review is a person.

   ───────────────────────────────────────────────────────────────────────
   THE TASK.  Make failure a value, and follow the change outward.

     1. Give `Ledger` an error TYPE, and return `result` from the
        operations that can fail.  The three failure modes keep the names
        and payloads they have today — the checks name them:

          Unknown_account of string
          Insufficient_funds of { required : int; available : int }
          Stale_sequence of { seq : int; last_seq : int }

     2. Update `module type LEDGER` to match.  This is the point of the
        exercise: after the change, the signature alone should answer
        "what can go wrong here" completely.

     3. Follow it outward through `App`, which is the caller.  Its
        `post_all` currently uses `try ... with`.  Its exposed type must
        not change — it still returns a ledger and a list of log lines.

     4. Then uncomment the PART B check block near the bottom and run
        again.

   Two things to decide rather than do on reflex:

     · Not every `raise` in this file is on an API boundary.  The test is
       whether the raise and the catch can both be seen at once, and
       whether anything outside the module can observe the difference.
       Apply that test to each `raise` here and decide, one at a time.
       The checks are the specification and will hold you to the answer.

     · When it all compiles, stop and look at `sweep`.  Today its happy
       path is four lines reading top to bottom.  Three of those lines
       can fail.  If your version is no longer four lines reading top to
       bottom, the types are right and the tool is wrong — and there is
       a real answer to that in this language, which is the second half
       of this unit.  It is a named language feature, not a trick; if
       you cannot find it, that is a good thing to go ask about.

   `describe_exn` becomes `describe : error -> string` — the checks call
   it by that name.  Notice on the way that `describe_exn` has a `| e ->`
   catch-all and CANNOT lose it: `exn` is an open type, so no match on it
   is ever exhaustive.  On a closed error type no catch-all is needed at
   all, which means adding a fourth failure mode later makes the compiler
   point at every place that must change.  That is Unit 2's totality
   argument arriving in the error path.

   ───────────────────────────────────────────────────────────────────────
   DONE WHEN
     $ bash /home/claude/ocaml-instructor/scripts/ocheck.sh unit5_failure.ml

     prints no warnings between "--- typecheck ---" and "(typechecks)",
     and the run's last line is

       unit5: all 30 checks passed

     with exit 0.  As shipped it prints `unit5: all 16 checks passed` —
     you start from working code, and the other 14 are in the commented
     PART B block.

   RULES
     OCaml 4.14, stdlib only.  Do not edit the checks: they are the
     specification.  If a check stops COMPILING after a change of yours,
     that is a finding about the change, not about the check.
   ═══════════════════════════════════════════════════════════════════════ *)


(* ---- 1. THE SIGNATURE -------------------------------------------------

   Read this as a caller would.  Every `val` here is a total function as
   far as the type system is concerned.  Three of them are not.          *)

module type LEDGER = sig
  type account = { id : string; balance : int; last_seq : int }
  type t

  exception Unknown_account of string
  exception Insufficient_funds of { required : int; available : int }
  exception Stale_sequence of { seq : int; last_seq : int }

  val empty : t
  val open_account : t -> string -> int -> t

  (* The `*_opt` convention: total, returns what it found or nothing.
     This one is already right.  Nothing to do to it. *)
  val find_opt : t -> string -> account option

  val balance : t -> string -> int
  val deposit : t -> string -> amount:int -> t
  val withdraw : t -> string -> amount:int -> seq:int -> t
  val transfer : t -> src:string -> dst:string -> amount:int -> seq:int -> t
  val sweep : t -> from:string -> into:string -> reserve:int -> seq:int -> t

  val duplicate_id_opt : t -> string option
  val describe_exn : exn -> string
end


(* ---- 2. THE MODULE ---------------------------------------------------- *)

module Ledger : LEDGER = struct
  type account = { id : string; balance : int; last_seq : int }
  type t = account list

  (* Raised by four of the operations below.  They are caught in
     `App.post_all`, which is in another module and finds out that it
     has to catch them by reading this comment. *)
  exception Unknown_account of string
  exception Insufficient_funds of { required : int; available : int }
  exception Stale_sequence of { seq : int; last_seq : int }

  let empty = []

  let open_account l id balance = l @ [ { id; balance; last_seq = 0 } ]

  let find_opt l id = List.find_opt (fun a -> a.id = id) l

  let put l a' = List.map (fun a -> if a.id = a'.id then a' else a) l

  let get l id =
    match find_opt l id with
    | Some a -> a
    | None -> raise (Unknown_account id)

  let balance l id = (get l id).balance

  let deposit l id ~amount =
    let a = get l id in
    put l { a with balance = a.balance + amount }

  let withdraw l id ~amount ~seq =
    let a = get l id in
    if seq <= a.last_seq then raise (Stale_sequence { seq; last_seq = a.last_seq })
    else if amount > a.balance then
      raise (Insufficient_funds { required = amount; available = a.balance })
    else put l { a with balance = a.balance - amount; last_seq = seq }

  let transfer l ~src ~dst ~amount ~seq =
    let l = withdraw l src ~amount ~seq in
    deposit l dst ~amount

  (* Three fallible steps, top to bottom.  Exceptions read very well
     here — that is the honest half of the argument, and it is why this
     style survives.  What they do not do is show up in the type. *)
  let sweep l ~from ~into ~reserve ~seq =
    let have = balance l from in
    let amount = have - reserve in
    if amount <= 0 then l
    else
      let l = withdraw l from ~amount ~seq in
      deposit l into ~amount

  (* An audit pass over an import that does not deduplicate: the first id
     that appears twice, if any.  `List.find_opt` alone will not do it —
     the answer depends on what has already been seen, so the traversal
     needs an accumulator and an early exit.

     `Dup` is declared, raised and caught inside the next eight lines,
     and is not exported by LEDGER. *)
  exception Dup of string

  let duplicate_id_opt l =
    try
      ignore
        (List.fold_left
           (fun seen a ->
             if List.mem a.id seen then raise (Dup a.id);
             a.id :: seen)
           [] l);
      None
    with Dup id -> Some id

  let describe_exn = function
    | Unknown_account id -> "unknown account " ^ id
    | Insufficient_funds { required; available } ->
        Printf.sprintf "insufficient funds: need %d, have %d" required available
    | Stale_sequence { seq; last_seq } ->
        Printf.sprintf "stale sequence %d (last was %d)" seq last_seq
    | e -> raise e
end


(* ---- 3. THE CALLER ----------------------------------------------------

   This is the "outward" part.  `post_all` is where the exceptions are
   caught and turned into log lines.  Note that a log LINE is a string by
   nature — that is a presentation boundary and it is fine.  An error
   VALUE being a string is a different thing entirely.                    *)

module App = struct
  type request =
    | Deposit of { account : string; amount : int }
    | Withdraw of { account : string; amount : int; seq : int }
    | Transfer of { src : string; dst : string; amount : int; seq : int }
    | Sweep of { from : string; into : string; reserve : int; seq : int }

  let tag = function
    | Deposit { account; _ } -> "deposit:" ^ account
    | Withdraw { account; _ } -> "withdraw:" ^ account
    | Transfer { src; dst; _ } -> "transfer:" ^ src ^ "->" ^ dst
    | Sweep { from; into; _ } -> "sweep:" ^ from ^ "->" ^ into

  let apply l = function
    | Deposit { account; amount } -> Ledger.deposit l account ~amount
    | Withdraw { account; amount; seq } -> Ledger.withdraw l account ~amount ~seq
    | Transfer { src; dst; amount; seq } -> Ledger.transfer l ~src ~dst ~amount ~seq
    | Sweep { from; into; reserve; seq } -> Ledger.sweep l ~from ~into ~reserve ~seq

  (* A failed request leaves the ledger exactly as it was: the fold keeps
     the old `l`.  Half-applied transfers are the bug this shape avoids. *)
  let post_all (l : Ledger.t) (rs : request list) : Ledger.t * string list =
    let l, log =
      List.fold_left
        (fun (l, log) r ->
          match apply l r with
          | l' -> (l', Printf.sprintf "ok %s" (tag r) :: log)
          | exception e ->
              (l, Printf.sprintf "rejected %s: %s" (tag r) (Ledger.describe_exn e) :: log))
        (l, []) rs
    in
    (l, List.rev log)
end


(* ═══════════════════════════════════════════════════════════════════════
   Below here is the harness and the checks.  The checks are the
   specification; do not edit them.
   ═══════════════════════════════════════════════════════════════════════ *)

let checks_run = ref 0
let failures = ref 0

let record name ok =
  incr checks_run;
  if ok then Printf.printf "PASS %s\n" name
  else begin
    incr failures;
    Printf.printf "FAIL %s\n" name
  end

let run_check (name, thunk) =
  match thunk () with
  | ok -> record name ok
  | exception e ->
      incr checks_run;
      incr failures;
      Printf.printf "FAIL %s  (raised %s)\n" name (Printexc.to_string e)

(* balance of an id, via the total accessor *)
let bal l id =
  match Ledger.find_opt l id with Some a -> Some a.Ledger.balance | None -> None

let base =
  let l = Ledger.open_account Ledger.empty "alice" 500 in
  Ledger.open_account l "bob" 100

let dup_ledger =
  let l = Ledger.open_account Ledger.empty "alice" 10 in
  let l = Ledger.open_account l "bob" 20 in
  let l = Ledger.open_account l "carol" 30 in
  Ledger.open_account l "bob" 40

open App

let post rs = App.post_all base rs
let ledger_of rs = fst (post rs)
let log_of rs = snd (post rs)


(* ---- PART A.  Green as shipped, and green after the conversion too:
        none of these mentions an exception or a result.  ---------------- *)

let checks_a : (string * (unit -> bool)) list =
  [
    ("find_opt/present", fun () -> bal base "alice" = Some 500);
    ("find_opt/absent", fun () -> Ledger.find_opt base "ghost" = None);
    ( "post_all/deposit-ok",
      fun () ->
        let rs = [ Deposit { account = "alice"; amount = 250 } ] in
        log_of rs = [ "ok deposit:alice" ] && bal (ledger_of rs) "alice" = Some 750 );
    ( "post_all/unknown-account",
      fun () ->
        let rs = [ Deposit { account = "ghost"; amount = 1 } ] in
        log_of rs = [ "rejected deposit:ghost: unknown account ghost" ]
        && bal (ledger_of rs) "alice" = Some 500 );
    ( "post_all/insufficient-funds",
      fun () ->
        let rs = [ Withdraw { account = "alice"; amount = 900; seq = 1 } ] in
        log_of rs
        = [ "rejected withdraw:alice: insufficient funds: need 900, have 500" ]
        && bal (ledger_of rs) "alice" = Some 500 );
    ( "post_all/stale-sequence",
      fun () ->
        let rs =
          [ Withdraw { account = "alice"; amount = 100; seq = 5 };
            Withdraw { account = "alice"; amount = 100; seq = 5 } ]
        in
        log_of rs
        = [ "ok withdraw:alice";
            "rejected withdraw:alice: stale sequence 5 (last was 5)" ]
        && bal (ledger_of rs) "alice" = Some 400 );
    ( "post_all/sequence-must-increase",
      fun () ->
        let rs =
          [ Withdraw { account = "alice"; amount = 10; seq = 7 };
            Withdraw { account = "alice"; amount = 10; seq = 3 };
            Withdraw { account = "alice"; amount = 10; seq = 8 } ]
        in
        log_of rs
        = [ "ok withdraw:alice";
            "rejected withdraw:alice: stale sequence 3 (last was 7)";
            "ok withdraw:alice" ]
        && bal (ledger_of rs) "alice" = Some 480 );
    ( "post_all/transfer-ok",
      fun () ->
        let rs = [ Transfer { src = "alice"; dst = "bob"; amount = 200; seq = 1 } ] in
        let l = ledger_of rs in
        log_of rs = [ "ok transfer:alice->bob" ]
        && bal l "alice" = Some 300
        && bal l "bob" = Some 300 );
    ( "post_all/transfer-to-ghost-is-atomic",
      fun () ->
        (* the debit succeeds, the credit does not; neither must stick *)
        let rs = [ Transfer { src = "alice"; dst = "ghost"; amount = 200; seq = 1 } ] in
        let l = ledger_of rs in
        log_of rs = [ "rejected transfer:alice->ghost: unknown account ghost" ]
        && bal l "alice" = Some 500
        && bal l "bob" = Some 100 );
    ( "post_all/sweep-ok",
      fun () ->
        let rs =
          [ Sweep { from = "alice"; into = "bob"; reserve = 200; seq = 1 } ]
        in
        let l = ledger_of rs in
        log_of rs = [ "ok sweep:alice->bob" ]
        && bal l "alice" = Some 200
        && bal l "bob" = Some 400 );
    ( "post_all/sweep-below-reserve-is-a-noop",
      fun () ->
        let rs =
          [ Sweep { from = "alice"; into = "bob"; reserve = 900; seq = 1 } ]
        in
        let l = ledger_of rs in
        log_of rs = [ "ok sweep:alice->bob" ]
        && bal l "alice" = Some 500
        && bal l "bob" = Some 100 );
    ( "post_all/sweep-unknown-source",
      fun () ->
        let rs =
          [ Sweep { from = "ghost"; into = "bob"; reserve = 0; seq = 1 } ]
        in
        log_of rs = [ "rejected sweep:ghost->bob: unknown account ghost" ]
        && bal (ledger_of rs) "bob" = Some 100 );
    ( "post_all/mixed-batch-keeps-going",
      fun () ->
        let rs =
          [ Deposit { account = "bob"; amount = 50 };
            Withdraw { account = "alice"; amount = 5000; seq = 1 };
            Transfer { src = "alice"; dst = "bob"; amount = 100; seq = 2 };
            Deposit { account = "nobody"; amount = 1 } ]
        in
        let l = ledger_of rs in
        log_of rs
        = [ "ok deposit:bob";
            "rejected withdraw:alice: insufficient funds: need 5000, have 500";
            "ok transfer:alice->bob";
            "rejected deposit:nobody: unknown account nobody" ]
        && bal l "alice" = Some 400
        && bal l "bob" = Some 250 );
    ("audit/no-duplicates", fun () -> Ledger.duplicate_id_opt base = None);
    ("audit/empty", fun () -> Ledger.duplicate_id_opt Ledger.empty = None);
    ("audit/finds-first-duplicate", fun () -> Ledger.duplicate_id_opt dup_ledger = Some "bob");
  ]


(* ---- PART B.  These do not compile until the conversion is done.
        UNCOMMENT the whole block below after step 3.  ------------------- *)

let checks_b : (string * (unit -> bool)) list =
  [
(* ══ UNCOMMENT FROM THE LINE BELOW ═════════════════════════════════════

    ( "error/is-a-closed-set-of-three",
      fun () ->
        (* No catch-all case here, deliberately.  If this stops compiling
           because your error type has a constructor it does not name,
           that is the compiler doing Unit 2's job on your new type. *)
        let which = function
          | Ledger.Unknown_account _ -> 1
          | Ledger.Insufficient_funds _ -> 2
          | Ledger.Stale_sequence _ -> 3
        in
        which (Ledger.Unknown_account "x") = 1
        && which (Ledger.Insufficient_funds { required = 1; available = 0 }) = 2
        && which (Ledger.Stale_sequence { seq = 1; last_seq = 2 }) = 3 );
    ( "balance/ok-is-a-result",
      fun () -> Ledger.balance base "alice" = Ok 500 );
    ( "balance/error-is-the-variant",
      fun () -> Ledger.balance base "ghost" = Error (Ledger.Unknown_account "ghost") );
    ( "withdraw/ok-carries-the-new-ledger",
      fun () ->
        match Ledger.withdraw base "alice" ~amount:100 ~seq:1 with
        | Ok l -> bal l "alice" = Some 400
        | Error _ -> false );
    ( "withdraw/insufficient-carries-both-numbers",
      fun () ->
        match Ledger.withdraw base "alice" ~amount:900 ~seq:1 with
        | Error (Ledger.Insufficient_funds { required; available }) ->
            required = 900 && available = 500
        | _ -> false );
    ( "withdraw/unknown-carries-the-id",
      fun () ->
        match Ledger.withdraw base "ghost" ~amount:1 ~seq:1 with
        | Error (Ledger.Unknown_account id) -> id = "ghost"
        | _ -> false );
    ( "withdraw/stale-carries-both-sequences",
      fun () ->
        match Ledger.withdraw base "alice" ~amount:1 ~seq:9 with
        | Error _ -> false
        | Ok l -> (
            match Ledger.withdraw l "alice" ~amount:1 ~seq:4 with
            | Error (Ledger.Stale_sequence { seq; last_seq }) ->
                seq = 4 && last_seq = 9
            | _ -> false) );
    ( "deposit/unknown-is-the-variant",
      fun () ->
        Ledger.deposit base "ghost" ~amount:1
        = Error (Ledger.Unknown_account "ghost") );
    ( "transfer/ok",
      fun () ->
        match Ledger.transfer base ~src:"alice" ~dst:"bob" ~amount:200 ~seq:1 with
        | Ok l -> bal l "alice" = Some 300 && bal l "bob" = Some 300
        | Error _ -> false );
    ( "transfer/debit-error-propagates-unchanged",
      fun () ->
        match Ledger.transfer base ~src:"alice" ~dst:"bob" ~amount:900 ~seq:1 with
        | Error (Ledger.Insufficient_funds { required = 900; available = 500 }) -> true
        | _ -> false );
    ( "transfer/credit-error-propagates-unchanged",
      fun () ->
        Ledger.transfer base ~src:"alice" ~dst:"ghost" ~amount:100 ~seq:1
        = Error (Ledger.Unknown_account "ghost") );
    ( "sweep/ok",
      fun () ->
        match Ledger.sweep base ~from:"alice" ~into:"bob" ~reserve:200 ~seq:1 with
        | Ok l -> bal l "alice" = Some 200 && bal l "bob" = Some 400
        | Error _ -> false );
    ( "sweep/stops-at-the-first-failing-step",
      fun () ->
        Ledger.sweep base ~from:"ghost" ~into:"bob" ~reserve:0 ~seq:1
        = Error (Ledger.Unknown_account "ghost") );
    ( "describe/is-total-over-the-error-type",
      fun () ->
        Ledger.describe (Ledger.Unknown_account "ghost") = "unknown account ghost"
        && Ledger.describe (Ledger.Insufficient_funds { required = 900; available = 500 })
           = "insufficient funds: need 900, have 500"
        && Ledger.describe (Ledger.Stale_sequence { seq = 5; last_seq = 5 })
           = "stale sequence 5 (last was 5)" );

   ══ TO THE LINE ABOVE ═════════════════════════════════════════════════ *)
  ]


let () =
  List.iter run_check (checks_a @ checks_b);
  print_newline ();
  if !failures = 0 then
    Printf.printf "unit5: all %d checks passed\n" !checks_run
  else begin
    Printf.printf "unit5: %d of %d checks FAILED\n" !failures !checks_run;
    exit 1
  end
