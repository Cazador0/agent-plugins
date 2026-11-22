(* ═══════════════════════════════════════════════════════════════════════
   UNIT 7 · PARAMETERISATION    Case: testing time
                                (XenServer-style policy over a clock)
   ═══════════════════════════════════════════════════════════════════════

   THE SITUATION.  Admission control for an API gateway.  Two components
   read a clock: `Limiter`, a fixed-window rate limiter, and `Freshness`,
   which decides whether a backend's heartbeat has gone stale.  Both call
   `Sys.time ()` in place, buried in the middle of the logic.  The suite
   below is green, and it is also nearly worthless — nothing in it
   exercises window rollover or staleness, because the only way to move
   `Sys.time ()` is to burn a minute of CPU.  Read the two boxed notes in
   PART A before you touch anything — one per component; they are the
   bug report.

   ───────────────────────────────────────────────────────────────────────
   THE TASK.  Make rollover and staleness checkable, instantly and
   deterministically.  No sleeping, no mocking library, no global patched
   at run time.

     0. DECIDE FIRST.  Two components, one clock problem each.  One of
        them wants to become a FUNCTOR over a `CLOCK` module.  The other
        wants a plain `~now:float` argument threaded through it, and
        turning it into a functor would make it worse.  They do not both
        want the same treatment, and which is which is the exercise.

        Before writing anything: count the clock call sites in each
        module, and count the call sites you would have to touch.  Then
        fill in the DECISION block below.  PART B's checks encode one
        answer.  Decide before you read them — reading first turns this
        into a typing exercise.

     1. Do it.  The exact names PART B calls for are in the CONTRACT
        block immediately after the DECISION block below.  It names both
        components, so it also answers step 0 — do not read it until you
        have written your two lines.

     2. RE-KEY THE REGISTRY.  `Registry` keys its buckets on the api key
        alone, so two tenants that happen to issue the same key share one
        limiter.  The key is `Client.t`.  Give `Client` a `compare` and
        build the map with `Map.Make (Client)`.  (Concatenating the two
        fields into a string also makes the check pass.  Don't.  A key
        with two fields is what `Map.Make` is for, and this is where most
        people meet a functor for the first time.)

     3. Uncomment the PART B block at the bottom and run.

   ───────────────────────────────────────────────────────────────────────
   DONE WHEN
     $ bash /home/claude/ocaml-instructor/scripts/ocheck.sh unit7_param.ml

     prints no warnings between "--- typecheck ---" and "(typechecks)",
     the run's last line is

       unit7: all 27 checks passed

     and it exits 0, in under a second of wall clock.  As shipped it
     prints `unit7: all 12 checks passed`: you start from working code,
     and the other 15 are in the commented PART B block.

   RULES
     OCaml 4.14, stdlib only.  No `Unix` — `ocheck.sh` does not link it,
     and `Sys.time ()` stands in for `Unix.gettimeofday ()` here for
     exactly that reason.  See the note in the WIRING section.
     Do not edit the checks: they are the specification.  If a check
     stops COMPILING after a change of yours, that is a finding about the
     change, not about the check.
   ═══════════════════════════════════════════════════════════════════════ *)


(* ---- 0. YOUR DECISION -------------------------------------------------

   Fill this in BEFORE you start, and leave it in the file.  Two lines.

     Functor over a CLOCK:  ______________
       because ..........................................................

     Plain ~now parameter:  ______________
       because ..........................................................

   The rule you are reaching for generalises past OCaml: parameterise at
   the seam you already need to test across.  A seam you cross once is
   an argument.                                                          *)


(* ---- THE CONTRACT — SPOILER, read after the block above is filled in --

   These are the names PART B calls.  Reading them tells you which
   component got which treatment, which is the one thing worth deciding
   for yourself.  Go back and fill in the DECISION block first.

     v v v v v v v v v v v v v v v v v v v v v v v v v v v v v v v v v

     module type CLOCK = sig val now : unit -> float end

     module Fake_clock : sig
       val now     : unit -> float
       val set     : float -> unit        (* jump the clock to t *)
       val advance : float -> unit        (* move it forward by d *)
     end

     module System_clock : CLOCK          (* wraps Sys.time () *)

   `Limiter` becomes a functor over CLOCK and keeps the API it has
   today.  The WIRING section then holds TWO instances of it — `Live`
   (over `System_clock`) and `Fixture` (over `Fake_clock`).  Two
   instances off one implementation is the whole point: if only one of
   them can exist, a clock got hardcoded again somewhere new.

   `Freshness` keeps its module name and gains a plain argument:

     Freshness.classify    : now:float -> max_age:float -> backend -> verdict
     Freshness.stale_names : now:float -> max_age:float -> backend list -> string list

   If your DECISION block said the opposite, that is the useful outcome
   of this exercise and not a wasted evening — go and argue with the
   reasoning in the reference solution's own DECISION block.            *)


(* ---- 1. THE KEY -------------------------------------------------------

   A client is a tenant plus an api key.  Two tenants can hand out the
   same key string; the pair is what identifies a caller.               *)

module Client = struct
  type t = { tenant : string; api_key : string }

  (* TODO(you): a Map keyed on this needs `val compare : t -> t -> int`. *)
end

(* Functor application, stdlib argument.  You have almost certainly
   written this line before without noticing it was a functor call.     *)
module Key_map = Map.Make (String)


(* ---- 2. THE RATE LIMITER ----------------------------------------------

   Fixed window: at most `limit` admissions per `window` seconds.  When
   the window elapses the counter resets and the next request starts a
   fresh one.  Count the `Sys.time ()` calls on your way through.       *)

module Limiter = struct
  type t = {
    limit : int;
    window : float;
    mutable window_start : float;
    mutable count : int;
  }

  let create ~limit ~window =
    { limit; window; window_start = Sys.time (); count = 0 }

  (* Roll the window forward if it has elapsed.  Takes `now` because its
     three callers have all just read the clock — note that this one is
     already parameterised, and that it did not help the tests at all. *)
  let roll t now =
    if now -. t.window_start >= t.window then begin
      t.window_start <- now;
      t.count <- 0
    end

  let allow t =
    let now = Sys.time () in
    roll t now;
    if t.count < t.limit then begin
      t.count <- t.count + 1;
      true
    end
    else false

  let remaining t =
    roll t (Sys.time ());
    t.limit - t.count

  (* Seconds until this caller may retry.  0.0 if it may retry now. *)
  let retry_after t =
    let now = Sys.time () in
    roll t now;
    if t.count < t.limit then 0.0 else t.window_start +. t.window -. now

  (* Absolute time at which the current window ends. *)
  let reset_at t = t.window_start +. t.window
end


(* ---- 3. BACKEND FRESHNESS ---------------------------------------------

   Heartbeats arrive from upstream already stamped with an absolute time,
   so this module invents nothing — it only compares.  Count the clock
   calls here too, and compare the number with the one above.           *)

module Freshness = struct
  type backend = { name : string; last_heartbeat : float }
  type verdict = Fresh | Stale of float  (* Stale carries the age *)

  let classify ~max_age b =
    let age = Sys.time () -. b.last_heartbeat in
    if age <= max_age then Fresh else Stale age

  let stale_names ~max_age bs =
    List.filter_map
      (fun b -> match classify ~max_age b with Fresh -> None | Stale _ -> Some b.name)
      bs
end


(* ---- 4. WIRING --------------------------------------------------------

   The composition root: the one place that says which clock the program
   runs on.  Today there is nothing to choose, so these are aliases.

   In a real gateway `System_clock.now` would be `Unix.gettimeofday ()`,
   which is wall clock rather than CPU time.  That needs `unix.cma` on
   the link line and is the one thing this exercise cannot do, because
   `ocheck.sh` compiles with a bare `ocamlc`.  If you want to see it, the
   command is

     ocamlc -o prog unix.cma prog.ml     (* dune: (libraries unix) *)

   and leaving `unix.cma` off gets you `Error: Unbound module Unix`,
   which reads like a broken install and is really an undeclared
   dependency.  `Sys.time ()` is stdlib and behaves the same way for our
   purposes: it moves on its own and you cannot make it jump.          *)

module Live = Limiter
module Fixture = Limiter


(* ---- 5. THE REGISTRY --------------------------------------------------

   One limiter per client, created on first sight.  Note that `Registry`
   has no clock of its own: it holds limiters, it does not read time.   *)

module Registry = struct
  type t = Live.t Key_map.t ref

  let create () : t = ref Key_map.empty

  let limiter_for (reg : t) (c : Client.t) ~limit ~window =
    match Key_map.find_opt c.Client.api_key !reg with
    | Some l -> l
    | None ->
        let l = Live.create ~limit ~window in
        reg := Key_map.add c.Client.api_key l !reg;
        l

  let allow reg c ~limit ~window = Live.allow (limiter_for reg c ~limit ~window)
  let remaining reg c ~limit ~window = Live.remaining (limiter_for reg c ~limit ~window)
  let tracked (reg : t) = Key_map.cardinal !reg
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


(* ---- PART B.  Empty as shipped; the block below redefines it. -------- *)

let checks_b : (string * (unit -> bool)) list = []

(* ══ UNCOMMENT FROM THE LINE BELOW ═════════════════════════════════════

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

   ══ TO THE LINE ABOVE ═════════════════════════════════════════════════ *)


let () =
  List.iter run_check (checks_a @ checks_b);
  print_newline ();
  if !failures = 0 then Printf.printf "unit7: all %d checks passed\n" !checks_run
  else begin
    Printf.printf "unit7: %d of %d checks FAILED\n" !failures !checks_run;
    exit 1
  end
