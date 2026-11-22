(* ═══════════════════════════════════════════════════════════════════════
   UNIT 8 · CONCURRENCY      Case: MirageOS, and Docker's VPNKit
   ═══════════════════════════════════════════════════════════════════════

   MirageOS compiles OCaml into a unikernel — a single-purpose image that
   boots on a hypervisor in milliseconds with no guest OS underneath, its
   TCP/IP stack linked in as ordinary OCaml libraries. Docker Desktop's
   VPNKit was built from those libraries: a userspace network stack, shipped
   inside a product used by millions.

   Getting there means picking the right tool, and this is where almost
   everyone goes wrong — not on syntax, on the distinction:

     PARALLELISM   Domain. CPU-bound work. Domains are OS-thread-backed and
                   NOT cheap: one per core, not one per task.
     CONCURRENCY   Eio (effects, direct style) or Lwt (promises). I/O-bound
                   work. Thousands in flight on a handful of cores.
     EFFECTS       The mechanism underneath. Most people consume them
                   through Eio rather than writing handlers.

   PART A needs no compiler features at all and runs on any OCaml.
   PART B needs OCaml 5.x — see the gate at the bottom.

   ───────────────────────────────────────────────────────────────────────
   PART A · THE TASK
     Implement `classify` below. For each workload, decide which of the
     three strategies it wants. One of them is a trap: the honest answer
     is that concurrency buys it nothing, and reaching for either tool
     would add machinery and complexity for no gain.

   DONE WHEN
     `bash scripts/ocheck.sh unit8_concurrency.ml` prints
     "unit8: all 9 checks passed" and exits 0.

   Decide before you read the assertions. If you work backwards from the
   test you'll pass it and learn nothing.
   ═══════════════════════════════════════════════════════════════════════ *)

type workload =
  | Resize_images of { count : int; seconds_each : float }
  | Serve_requests of { count : int; wait_seconds : float }
  | Simulate of { steps : int }              (* each step reads the previous step's
                                                 result — strictly sequential *)
  | Grep_tree of { files : int; bytes : int }
  | Poll_endpoints of { hosts : int; timeout_s : float }

type strategy =
  | Domain_pool of int      (* n domains — CPU-bound, n ≈ core count *)
  | Fibers                  (* Eio/Lwt — I/O-bound, many in flight *)
  | Neither                 (* nothing to overlap; added machinery is a cost *)

let cores = 8               (* pretend this machine *)

(* ---- YOUR IMPLEMENTATION -------------------------------------------- *)
(* let classify : workload -> strategy = function ... *)

let classify = function
  (* CPU-bound: real work per item, nothing waiting. One domain per core —
     more domains than cores just adds OS threads contending for the same
     cores, which is slower, not faster. *)
  | Resize_images _ -> Domain_pool cores
  (* Sequential by construction: each step reads the previous result. There
     is nothing to overlap, so either tool adds machinery and latency and
     buys no throughput. Saying "neither" is the skill here. *)
  | Simulate _ -> Neither
  (* All three are waiting, not computing. Thousands in flight on a handful
     of cores is exactly what fibers are for; a domain each would cost an
     OS thread apiece to sit idle on a syscall. *)
  | Serve_requests _ | Grep_tree _ | Poll_endpoints _ -> Fibers


(* ---- checks --------------------------------------------------------- *)
let failures = ref 0
let todo = ref 0
let check name f =
  match f () with
  | true -> Printf.printf "PASS %s\n" name
  | false -> incr failures; Printf.printf "FAIL %s\n" name
  | exception Failure msg when msg = "TODO" -> incr todo; Printf.printf "TODO %s\n" name
  | exception e -> incr failures; Printf.printf "FAIL %s (raised %s)\n" name (Printexc.to_string e)

let () =
  check "images are CPU-bound -> a domain pool sized to cores"
    (fun () -> classify (Resize_images { count = 10_000; seconds_each = 0.4 })
               = Domain_pool cores);
  check "requests are I/O-bound -> fibers, not domains"
    (fun () -> classify (Serve_requests { count = 10_000; wait_seconds = 0.9 })
               = Fibers);
  check "10k requests do NOT want 10k domains"
    (fun () -> classify (Serve_requests { count = 10_000; wait_seconds = 0.9 })
               <> Domain_pool 10_000);
  check "one long simulation has nothing to overlap -> Neither"
    (fun () -> classify (Simulate { steps = 1_000_000_000 }) = Neither);
  check "a simulation is not magically parallel"
    (fun () -> classify (Simulate { steps = 1_000_000_000 }) <> Domain_pool cores);
  check "grepping many files is I/O-bound -> fibers"
    (fun () -> classify (Grep_tree { files = 50_000; bytes = 4_000_000_000 }) = Fibers);
  check "polling hosts is waiting, not computing -> fibers"
    (fun () -> classify (Poll_endpoints { hosts = 2_000; timeout_s = 5.0 }) = Fibers);
  check "a domain pool is never larger than the core count"
    (fun () -> List.for_all
        (fun w -> match classify w with Domain_pool n -> n <= cores | _ -> true)
        [ Resize_images { count = 10; seconds_each = 0.1 };
          Serve_requests { count = 10; wait_seconds = 0.1 };
          Simulate { steps = 10 };
          Grep_tree { files = 10; bytes = 10 };
          Poll_endpoints { hosts = 10; timeout_s = 0.1 } ]);
  check "every workload is classified (no unhandled case)"
    (fun () -> List.for_all (fun w -> match classify w with _ -> true)
        [ Resize_images { count = 1; seconds_each = 1.0 };
          Serve_requests { count = 1; wait_seconds = 1.0 };
          Simulate { steps = 1 };
          Grep_tree { files = 1; bytes = 1 };
          Poll_endpoints { hosts = 1; timeout_s = 1.0 } ]);
  if !todo > 0 then (Printf.printf "unit8: %d TODO\n" !todo; exit 1)
  else if !failures > 0 then (Printf.printf "unit8: %d of 9 checks FAILED\n" !failures; exit 1)
  else print_endline "unit8: all 9 checks passed"

(* ═══════════════════════════════════════════════════════════════════════
   PART B · REQUIRES OCaml 5.x — CHECK BEFORE YOU START
     Run `bash scripts/ocaml_env.sh`. If it reports 4.x, stop here: you
     cannot run a single line of Part B, and reading effect code you can't
     execute is worse than not reading it. Part A is the durable half —
     the distinction outlives every library named below.

     On 5.x, `references/case-studies.md` Case 8 has the verified handler
     (note the comma: `| effect (Xchg n), k ->`, and 5.3+ for that syntax).
   ═══════════════════════════════════════════════════════════════════════ *)
