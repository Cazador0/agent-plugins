(* ═══════════════════════════════════════════════════════════════════════
   UNIT 5 · FAILURE — REFERENCE SOLUTION for unit5_failure.ml
   Do not hand this to the learner until after they have shipped their own.
   OCaml 4.14, stdlib only.

   What changed, and what deliberately did not:

     · The three failure modes that CROSS THE API BOUNDARY moved from
       `exception` to a `type error` variant, and the four operations
       that can hit them now return `(_, error) result`.  The signature
       now answers "what can go wrong here" on its own.

     · `Dup`, inside `duplicate_id_opt`, stayed an exception.  See the
       comment at its definition.  Converting it is the overcorrection.

     · `find_opt` was already right and was not touched.

     · `describe_exn` became `describe : error -> string` and LOST its
       `| e -> raise e` catch-all.  It is now total, so a fourth failure
       mode would make the compiler point straight at it.

     · `sweep` is three fallible steps in a row.  With `let*` it still
       reads top to bottom; with `match` it is four levels of staircase.
       Same types either way — this is the tool, not the design.

     · `App.post_all` kept its type.  The `try ... with` became a match
       on `result`, and the `| exception e ->` catch-all — which used to
       swallow Stack_overflow and every bug in `apply` along with the
       three errors it meant to handle — is gone.
   ═══════════════════════════════════════════════════════════════════════ *)


(* ---- 1. THE SIGNATURE ------------------------------------------------- *)

module type LEDGER = sig
  type account = { id : string; balance : int; last_seq : int }
  type t

  (* The whole point: this is now part of the public specification, and
     it is a CLOSED set.  Adding a failure mode is a variant addition,
     which Unit 2 already taught how to follow through every call site. *)
  type error =
    | Unknown_account of string
    | Insufficient_funds of { required : int; available : int }
    | Stale_sequence of { seq : int; last_seq : int }

  val empty : t
  val open_account : t -> string -> int -> t

  (* Total.  The `*_opt` convention.  Unchanged — it was already right,
     and "absent" here is an ordinary answer, not a failure. *)
  val find_opt : t -> string -> account option

  val balance : t -> string -> (int, error) result
  val deposit : t -> string -> amount:int -> (t, error) result
  val withdraw : t -> string -> amount:int -> seq:int -> (t, error) result

  val transfer :
    t -> src:string -> dst:string -> amount:int -> seq:int -> (t, error) result

  val sweep :
    t -> from:string -> into:string -> reserve:int -> seq:int -> (t, error) result

  (* Still `option`, still not `result`.  There is exactly one way for
     this to have no answer and the caller needs no detail about it. *)
  val duplicate_id_opt : t -> string option

  val describe : error -> string
end


(* ---- 2. THE MODULE ---------------------------------------------------- *)

module Ledger : LEDGER = struct
  type account = { id : string; balance : int; last_seq : int }
  type t = account list

  type error =
    | Unknown_account of string
    | Insufficient_funds of { required : int; available : int }
    | Stale_sequence of { seq : int; last_seq : int }

  (* Binding operator.  `let* x = e in body` is `Result.bind e (fun x -> body)`.
     Not exported by LEDGER, so it is a local convenience, not part of the
     interface.  Available since OCaml 4.08; `Result.bind` since 4.08 too. *)
  let ( let* ) = Result.bind

  let empty = []

  let open_account l id balance = l @ [ { id; balance; last_seq = 0 } ]

  let find_opt l id = List.find_opt (fun a -> a.id = id) l

  let put l a' = List.map (fun a -> if a.id = a'.id then a' else a) l

  (* Was: `| None -> raise (Unknown_account id)`.  This is the internal
     lookup, and it DOES convert — not because it is a lookup, but because
     every one of its callers is a public operation whose caller has to be
     told.  The raise was three lines from the boundary, not from a catch. *)
  let get l id =
    match find_opt l id with Some a -> Ok a | None -> Error (Unknown_account id)

  let balance l id =
    let* a = get l id in
    Ok a.balance

  let deposit l id ~amount =
    let* a = get l id in
    Ok (put l { a with balance = a.balance + amount })

  let withdraw l id ~amount ~seq =
    let* a = get l id in
    if seq <= a.last_seq then Error (Stale_sequence { seq; last_seq = a.last_seq })
    else if amount > a.balance then
      Error (Insufficient_funds { required = amount; available = a.balance })
    else Ok (put l { a with balance = a.balance - amount; last_seq = seq })

  (* Two fallible steps.  The debit's error propagates unchanged, and the
     intermediate ledger never escapes on the failing path. *)
  let transfer l ~src ~dst ~amount ~seq =
    let* l = withdraw l src ~amount ~seq in
    deposit l dst ~amount

  (* Three fallible steps.  Compare against the same function written
     with nested `match`:

       match balance l from with
       | Error e -> Error e
       | Ok have ->
           let amount = have - reserve in
           if amount <= 0 then Ok l
           else (
             match withdraw l from ~amount ~seq with
             | Error e -> Error e
             | Ok l -> (
                 match deposit l into ~amount with
                 | Error e -> Error e
                 | Ok l -> Ok l))

     Identical types, identical behaviour, and the shape of the happy
     path is now unreadable.  Every one of those `| Error e -> Error e`
     arms is `Result.bind` written out by hand. *)
  let sweep l ~from ~into ~reserve ~seq =
    let* have = balance l from in
    let amount = have - reserve in
    if amount <= 0 then Ok l
    else
      let* l = withdraw l from ~amount ~seq in
      deposit l into ~amount

  (* THIS ONE STAYS AN EXCEPTION, deliberately.

     `Dup` is declared, raised and caught inside these eight lines.  It is
     local control flow — an early exit from a traversal — and the raise
     and the catch are both visible at once on one screen.  It is not in
     LEDGER, so the type system's complaint ("nothing tells the caller
     this can raise") does not apply: there is no caller to tell.  A
     caller of `duplicate_id_opt` sees `string option`, which is the whole
     truth about it.

     Converting this to `result` would buy nothing and cost a needless
     error constructor in the public type.  The rule is not "never
     raise" — it is "do not raise ACROSS AN API BOUNDARY, because the
     signature cannot say so". *)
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

  (* Total.  No `| e -> raise e`, and none is possible to need: `error`
     is closed, where `exn` is open.  Add a fourth constructor and the
     compiler stops here first. *)
  let describe = function
    | Unknown_account id -> "unknown account " ^ id
    | Insufficient_funds { required; available } ->
        Printf.sprintf "insufficient funds: need %d, have %d" required available
    | Stale_sequence { seq; last_seq } ->
        Printf.sprintf "stale sequence %d (last was %d)" seq last_seq
end


(* ---- 3. THE CALLER ---------------------------------------------------- *)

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

  (* Same type as before, and the log line is still a string — that is a
     presentation boundary and it was never the problem.  What changed is
     that the failure arm is now reachable only through `Error`, so a bug
     inside `apply` crashes loudly instead of being logged as a rejected
     request. *)
  let post_all (l : Ledger.t) (rs : request list) : Ledger.t * string list =
    let l, log =
      List.fold_left
        (fun (l, log) r ->
          match apply l r with
          | Ok l' -> (l', Printf.sprintf "ok %s" (tag r) :: log)
          | Error e ->
              (l, Printf.sprintf "rejected %s: %s" (tag r) (Ledger.describe e) :: log))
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
