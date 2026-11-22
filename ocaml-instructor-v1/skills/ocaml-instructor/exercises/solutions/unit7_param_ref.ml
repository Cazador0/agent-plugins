(* ═══════════════════════════════════════════════════════════════════════
   UNIT 7 · PARAMETERISATION — REFERENCE SOLUTION
   Case: testing time (XenServer-style policy over a clock)

     bash /home/claude/ocaml-instructor/scripts/ocheck.sh \
          /home/claude/ocaml-instructor/exercises/solutions/unit7_param_ref.ml

   → 27 checks, exit 0.  Measured: 3 ms for the suite itself, 45 ms end
   to end including compile and link.  No sleeping, no mocking library,
   no global patched at run time, no `Unix`.

   Reverting `Limiter` to a hardcoded `Sys.time ()` while keeping
   everything else fails 7 of the 27 and exits 1 — the four `rollover/*`
   checks plus three `clock/*` ones.  Those checks are therefore real
   evidence and not decoration.
   ═══════════════════════════════════════════════════════════════════════ *)


(* ---- 0. THE DECISION -------------------------------------------------

   Two components, one clock problem each, and deliberately two different
   answers.  The split is the whole exercise; the functor is the easy
   half.

     Functor over a CLOCK:  Limiter
       Four call sites (`create`, `allow`, `remaining`, `retry_after`),
       and they are not incidental — the clock IS the state machine here.
       A `~now` parameter would have to be threaded through every one of
       them and then through `Registry.allow`, `Registry.remaining` and
       every future caller, which means every caller of a rate limiter
       has to hold an opinion about what time it is.  And "does the
       window roll over" is the behaviour under test, so the clock is a
       seam we already test across.  One dependency, one clear seam:
       exactly the shape a functor is for.

     Plain ~now parameter:  Freshness
       ONE call site.  `classify` is a pure comparison of two absolute
       times that happens to fetch one of them itself; `stale_names` just
       forwards.  Making this a functor buys a `CLOCK` argument, a
       `module Freshness_impl (C : CLOCK)`, an instantiation in the
       wiring section and an extra indirection for readers — in exchange
       for nothing that `~now:100.0` does not already give, at one call
       site, in one line.  It also makes a genuinely useful thing harder:
       with `~now` a caller can classify the same fleet at two different
       instants in one expression (see the PART B check that does), which
       a module-level clock cannot express at all without two instances.

   The heuristic, in a form that outlives OCaml: parameterise at the seam
   you already need to test across.  A seam you cross once is an
   argument.  Count call sites before you reach for the bigger tool.

   The third component is the interesting one: `Registry` reads no clock,
   so it does NOT become a functor over CLOCK, and it does not have to be
   a functor over the limiter either.  It names one instance (`Live`) and
   gets on with it.  Functorising the whole call graph because one leaf
   needed it is the standard way functor-heavy code becomes unreadable. *)


(* ---- 1. THE KEY -------------------------------------------------------

   The registry keys on the pair, not on the api key, so two tenants that
   issue the same key string get separate buckets.  `compare` is a
   lexicographic fold over the fields, shortcutting on the first
   difference — the ordinary shape for a multi-field key.               *)

module Client = struct
  type t = { tenant : string; api_key : string }

  let compare a b =
    match String.compare a.tenant b.tenant with
    | 0 -> String.compare a.api_key b.api_key
    | c -> c
end

(* `Map.Make` is a functor and `Client` is its argument: the exercise's
   own move, done by the stdlib.  `Client` has more in it than
   `Map.OrderedType` asks for (a record type, two fields) and that is
   fine — the argument only has to satisfy the signature, not match it. *)
module Client_map = Map.Make (Client)


(* ---- 2. THE CLOCK -----------------------------------------------------

   One dependency, stated as a signature.  Keep it this small: a CLOCK
   that also knows how to sleep, or to format a date, is a CLOCK that is
   annoying to fake.                                                    *)

module type CLOCK = sig
  val now : unit -> float
end

(* In a real gateway this is `Unix.gettimeofday ()` — wall clock, not CPU
   time.  That needs `unix.cma` on the link line:

     ocamlc -o prog unix.cma prog.ml          (* dune: (libraries unix) *)

   Leave `unix.cma` off and you get `Error: Unbound module Unix`, which
   reads like a broken install and is really an undeclared dependency.
   `ocheck.sh` links neither, so this file uses `Sys.time ()`, which is
   stdlib and shares the property that matters: it moves on its own and
   nothing in a test can make it jump.                                  *)
module System_clock : CLOCK = struct
  let now () = Sys.time ()
end

(* Deliberately NOT ascribed `: CLOCK` — the tests need `set` and
   `advance`, which CLOCK does not mention.  `Limiter (Fake_clock)` still
   typechecks: a functor argument only has to satisfy the signature. *)
module Fake_clock = struct
  let t = ref 0.0
  let now () = !t
  let set x = t := x
  let advance d = t := !t +. d
end


(* ---- 3. THE RATE LIMITER ----------------------------------------------

   Same code as before; the four `Sys.time ()` calls became `C.now ()`.
   That is the entire diff, and it is the point: the substitution happens
   at compile time and the type system checks that the fake satisfies the
   same contract as the real one.                                       *)

module Limiter (C : CLOCK) = struct
  type t = {
    limit : int;
    window : float;
    mutable window_start : float;
    mutable count : int;
  }

  let create ~limit ~window =
    { limit; window; window_start = C.now (); count = 0 }

  let roll t now =
    if now -. t.window_start >= t.window then begin
      t.window_start <- now;
      t.count <- 0
    end

  let allow t =
    let now = C.now () in
    roll t now;
    if t.count < t.limit then begin
      t.count <- t.count + 1;
      true
    end
    else false

  let remaining t =
    roll t (C.now ());
    t.limit - t.count

  let retry_after t =
    let now = C.now () in
    roll t now;
    if t.count < t.limit then 0.0 else t.window_start +. t.window -. now

  let reset_at t = t.window_start +. t.window
end


(* ---- 4. BACKEND FRESHNESS ---------------------------------------------

   The other answer.  `~now` moved to the two signatures and the module
   stayed a module.  Note that `stale_names` forwards `~now` and did not
   need to grow a clock of its own — the parameter travels the same one
   hop the functor would have.                                          *)

module Freshness = struct
  type backend = { name : string; last_heartbeat : float }
  type verdict = Fresh | Stale of float

  let classify ~now ~max_age b =
    let age = now -. b.last_heartbeat in
    if age <= max_age then Fresh else Stale age

  let stale_names ~now ~max_age bs =
    List.filter_map
      (fun b ->
        match classify ~now ~max_age b with Fresh -> None | Stale _ -> Some b.name)
      bs
end


(* ---- 5. WIRING --------------------------------------------------------

   The composition root, and now it actually chooses something.  Two
   instances off one implementation: if only one of these can be built,
   a clock got hardcoded again somewhere new.                           *)

module Live = Limiter (System_clock)
module Fixture = Limiter (Fake_clock)


(* ---- 6. THE REGISTRY --------------------------------------------------

   Unchanged except for the key.  `Registry` reads no clock, so it takes
   no CLOCK: it names `Live` and stops.  Making it `Registry (L : LIMITER)`
   would be the over-application — a second functor, a second
   instantiation, and a `LIMITER` signature to maintain, all to move a
   decision that already lives one section up.                          *)

module Registry = struct
  type t = Live.t Client_map.t ref

  let create () : t = ref Client_map.empty

  let limiter_for (reg : t) (c : Client.t) ~limit ~window =
    match Client_map.find_opt c !reg with
    | Some l -> l
    | None ->
        let l = Live.create ~limit ~window in
        reg := Client_map.add c l !reg;
        l

  let allow reg c ~limit ~window = Live.allow (limiter_for reg c ~limit ~window)
  let remaining reg c ~limit ~window = Live.remaining (limiter_for reg c ~limit ~window)
  let tracked (reg : t) = Client_map.cardinal !reg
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

let acme_k1 = { Client.tenant = "acme"; api_key = "k1" }
let acme_k2 = { Client.tenant = "acme"; api_key = "k2" }
let beta_k1 = { Client.tenant = "beta"; api_key = "k1" }


(* ---- PART A.  Green as shipped, and green after the change too.
        Every check here holds whatever the clock is doing, which is
        precisely why none of them is worth much.  --------------------- *)

let checks_a : (string * (unit -> bool)) list =
  [
    ( "limiter/admits-up-to-the-limit",
      fun () ->
        let l = Fixture.create ~limit:3 ~window:60.0 in
        Fixture.allow l && Fixture.allow l && Fixture.allow l );
    ( "limiter/denies-past-the-limit",
      fun () ->
        let l = Fixture.create ~limit:2 ~window:60.0 in
        let a = Fixture.allow l in
        let b = Fixture.allow l in
        a && b && (not (Fixture.allow l)) && not (Fixture.allow l) );
    ( "limiter/remaining-counts-down",
      fun () ->
        let l = Fixture.create ~limit:3 ~window:60.0 in
        let r0 = Fixture.remaining l in
        ignore (Fixture.allow l);
        let r1 = Fixture.remaining l in
        ignore (Fixture.allow l);
        r0 = 3 && r1 = 2 && Fixture.remaining l = 1 );
    ( "limiter/limit-zero-admits-nothing",
      fun () ->
        let l = Fixture.create ~limit:0 ~window:60.0 in
        (not (Fixture.allow l)) && Fixture.remaining l = 0 );
    ( "limiter/instances-are-independent",
      fun () ->
        let a = Fixture.create ~limit:1 ~window:60.0 in
        let b = Fixture.create ~limit:1 ~window:60.0 in
        Fixture.allow a && Fixture.allow b && (not (Fixture.allow a))
        && not (Fixture.allow b) );
    ( "limiter/retry-after-is-zero-while-under-the-limit",
      fun () ->
        let l = Fixture.create ~limit:2 ~window:60.0 in
        Fixture.retry_after l = 0.0
        && Fixture.allow l
        && Fixture.retry_after l = 0.0 );
    (* Bounds, not values: with a clock we cannot place, this is the
       strongest thing that can be said about `retry_after` when the
       limiter is full.  Compare with the PART B version. *)
    ( "limiter/retry-after-is-inside-the-window-when-full",
      fun () ->
        let l = Fixture.create ~limit:1 ~window:60.0 in
        ignore (Fixture.allow l);
        let r = Fixture.retry_after l in
        r > 0.0 && r <= 60.0 );
    ( "limiter/reset-at-is-one-window-after-the-start",
      fun () ->
        let l = Fixture.create ~limit:1 ~window:30.0 in
        Fixture.reset_at l -. Fixture.retry_after l > 0.0 );
    (* The production instance is exercised too — same code, other clock. *)
    ( "live/behaves-like-the-fixture",
      fun () ->
        let l = Live.create ~limit:2 ~window:60.0 in
        Live.allow l && Live.allow l && not (Live.allow l) );

    (* ─── commented out 2026-03-11 ──────────────────────────────────────
       This is the check we actually want and cannot have.  It needs the
       clock to be somewhere specific and then somewhere else, and the
       only handle on `Sys.time ()` is to burn a minute of CPU.  The
       `Unix.sleep 61` version of it made the suite take a minute, still
       flaked under CI load, and was deleted.  Nothing below exercises
       window rollover AT ALL.

         ( "limiter/window-rolls-over", fun () ->
             let l = Limiter.create ~limit:2 ~window:60.0 in
             ignore (Limiter.allow l); ignore (Limiter.allow l);
             assert (not (Limiter.allow l));
             Unix.sleep 61;                    (* <-- the problem *)
             Limiter.allow l );
       ───────────────────────────────────────────────────────────────── *)

    ( "registry/creates-one-bucket-per-key-it-has-seen",
      fun () ->
        let r = Registry.create () in
        let allow c = Registry.allow r c ~limit:1 ~window:60.0 in
        let a = allow acme_k1 in
        let b = allow acme_k2 in
        a && b && Registry.tracked r = 2 );
    ( "registry/a-bucket-persists-across-calls",
      fun () ->
        let r = Registry.create () in
        let allow c = Registry.allow r c ~limit:2 ~window:60.0 in
        let a = allow acme_k1 in
        let b = allow acme_k1 in
        a && b
        && (not (allow acme_k1))
        && Registry.tracked r = 1
        && Registry.remaining r acme_k1 ~limit:2 ~window:60.0 = 0 );
    ( "registry/one-client-cannot-spend-another-clients-budget",
      fun () ->
        let r = Registry.create () in
        let allow c = Registry.allow r c ~limit:1 ~window:60.0 in
        let a = allow acme_k1 in
        let denied = not (allow acme_k1) in
        a && denied && allow acme_k2 );
    (* ─── nothing here checks `Freshness` at all, and that is the
       second half of the bug report.  A heartbeat is an absolute time
       and "stale" means "older than max_age AT SOME INSTANT" — and this
       suite cannot name an instant.  Everything we tried was circular:
       compare `Sys.time ()` against itself and it is always Fresh;
       stamp a heartbeat far enough in the past and it is Stale for any
       max_age at all.  Both prove the code compiles and nothing else.
       There is no check anywhere that puts a backend on either side of
       a boundary, which is the only thing this module does.

         ( "freshness/goes-stale-after-max-age", fun () ->
             let b = { Freshness.name = "db"; last_heartbeat = ??? } in
             Freshness.classify ~max_age:30.0 b = Freshness.Stale 60.0 );
                                                          (*  ^^^ no
             value goes in that hole: it would have to be written in
             terms of a `Sys.time ()` we cannot read at test-writing
             time, and reading it inside the check makes the check
             tautological. *)
       ───────────────────────────────────────────────────────────────── *)
  ]




let checks_b : (string * (unit -> bool)) list =
  [
    (* ---- the check this whole unit exists for.  It cannot pass while
       the clock is `Sys.time ()`: no arrangement of these four lines
       moves a CPU-time clock sixty seconds forward. ------------------- *)
    ( "rollover/window-rolls-over-when-the-clock-advances",
      fun () ->
        Fake_clock.set 1000.0;
        let l = Fixture.create ~limit:2 ~window:60.0 in
        let a = Fixture.allow l in
        let b = Fixture.allow l in
        let denied = not (Fixture.allow l) in
        Fake_clock.advance 60.0;
        a && b && denied && Fixture.allow l );
    ( "rollover/is-exact-at-the-window-boundary",
      fun () ->
        Fake_clock.set 0.0;
        let l = Fixture.create ~limit:1 ~window:10.0 in
        let a = Fixture.allow l in
        Fake_clock.advance 9.5;
        let still_denied = not (Fixture.allow l) in
        Fake_clock.advance 0.5;
        a && still_denied && Fixture.allow l );
    ( "rollover/a-new-window-restores-the-full-budget",
      fun () ->
        Fake_clock.set 500.0;
        let l = Fixture.create ~limit:3 ~window:20.0 in
        ignore (Fixture.allow l);
        ignore (Fixture.allow l);
        let mid = Fixture.remaining l in
        Fake_clock.advance 20.0;
        mid = 1 && Fixture.remaining l = 3 );
    ( "rollover/an-idle-caller-is-not-punished-for-being-idle",
      fun () ->
        Fake_clock.set 0.0;
        let l = Fixture.create ~limit:1 ~window:5.0 in
        let ok = ref true in
        for _ = 1 to 100 do
          if not (Fixture.allow l) then ok := false;
          Fake_clock.advance 5.0
        done;
        !ok );
    (* Exact values, not bounds.  This is what the fake clock buys that
       PART A's `limiter/retry-after-is-inside-the-window` cannot. *)
    ( "clock/retry-after-is-an-exact-value-now",
      fun () ->
        Fake_clock.set 1000.0;
        let l = Fixture.create ~limit:2 ~window:60.0 in
        ignore (Fixture.allow l);
        ignore (Fixture.allow l);
        let full = Fixture.retry_after l in
        Fake_clock.advance 25.0;
        full = 60.0 && Fixture.retry_after l = 35.0 );
    ( "clock/reset-at-is-an-exact-value-now",
      fun () ->
        Fake_clock.set 42.0;
        let l = Fixture.create ~limit:1 ~window:8.0 in
        Fixture.reset_at l = 50.0 );
    ( "clock/fake-clock-only-moves-when-the-test-moves-it",
      fun () ->
        Fake_clock.set 7.0;
        let a = Fake_clock.now () in
        let l = Fixture.create ~limit:5 ~window:1.0 in
        for _ = 1 to 1000 do ignore (Fixture.allow l) done;
        a = 7.0 && Fake_clock.now () = 7.0 );
    (* Two instances off one implementation.  If `Live` cannot be built,
       the clock got hardcoded again somewhere new. *)
    ( "clock/live-and-fixture-are-independent-instances",
      fun () ->
        Fake_clock.set 0.0;
        let live = Live.create ~limit:1 ~window:60.0 in
        let fake = Fixture.create ~limit:1 ~window:60.0 in
        let a = Live.allow live && Fixture.allow fake in
        let b = (not (Live.allow live)) && not (Fixture.allow fake) in
        Fake_clock.advance 61.0;
        (* only the fixture's window moved *)
        a && b && Fixture.allow fake && not (Live.allow live) );
    ( "clock/system-clock-satisfies-CLOCK-and-is-not-the-fake-one",
      fun () ->
        let module C = (System_clock : CLOCK) in
        Fake_clock.set 999_999.0;
        let t = C.now () in
        t >= 0.0 && t < 999_999.0 );

    (* ---- the second component.  A different answer, on purpose. ----- *)
    ( "freshness/fresh-inside-max-age",
      fun () ->
        Freshness.classify ~now:100.0 ~max_age:30.0
          { Freshness.name = "db"; last_heartbeat = 80.0 }
        = Freshness.Fresh );
    ( "freshness/max-age-exactly-is-still-fresh",
      fun () ->
        Freshness.classify ~now:100.0 ~max_age:30.0
          { Freshness.name = "db"; last_heartbeat = 70.0 }
        = Freshness.Fresh );
    ( "freshness/stale-carries-the-exact-age",
      fun () ->
        Freshness.classify ~now:100.0 ~max_age:30.0
          { Freshness.name = "db"; last_heartbeat = 40.0 }
        = Freshness.Stale 60.0 );
    ( "freshness/same-fleet-two-instants-two-answers",
      fun () ->
        let fleet =
          [ { Freshness.name = "db"; last_heartbeat = 90.0 };
            { Freshness.name = "cache"; last_heartbeat = 50.0 };
            { Freshness.name = "search"; last_heartbeat = 10.0 } ]
        in
        Freshness.stale_names ~now:100.0 ~max_age:30.0 fleet = [ "cache"; "search" ]
        && Freshness.stale_names ~now:100.0 ~max_age:95.0 fleet = []
        && Freshness.stale_names ~now:200.0 ~max_age:30.0 fleet
           = [ "db"; "cache"; "search" ] );

    (* ---- the custom map key ----------------------------------------- *)
    ( "client/compare-is-a-total-order-over-both-fields",
      fun () ->
        Client.compare acme_k1 acme_k1 = 0
        && Client.compare acme_k1 acme_k2 < 0
        && Client.compare acme_k2 acme_k1 > 0
        && Client.compare acme_k1 beta_k1 < 0
        && Client.compare beta_k1 acme_k2 > 0 );
    ( "registry/two-tenants-sharing-an-api-key-do-not-share-a-bucket",
      fun () ->
        let r = Registry.create () in
        let allow c = Registry.allow r c ~limit:1 ~window:60.0 in
        let a = allow acme_k1 in
        let b = allow beta_k1 in
        a && b && Registry.tracked r = 2
        && (not (allow acme_k1))
        && not (allow beta_k1) );
  ]



let () =
  List.iter run_check (checks_a @ checks_b);
  print_newline ();
  if !failures = 0 then Printf.printf "unit7: all %d checks passed\n" !checks_run
  else begin
    Printf.printf "unit7: %d of %d checks FAILED\n" !failures !checks_run;
    exit 1
  end
