(* ====================================================================
   UNIT 3 - FLOW.   "The telemetry job that got slow."
   ====================================================================

   SITUATION
     A batch job counts word frequencies in log lines.  It was written
     by someone fluent in Go, it passed review, and it was fine at
     5,000 lines a day.  At 200,000 it takes minutes, and nobody can
     see why from reading it - because `count_naive` below looks
     completely reasonable.  There are three independent quadratics
     hiding in its seven lines.

   THE TASK
     PART A - the rewrite.  `count_naive` works and its checks pass as
     shipped.  Do not change it.  Write it twice more instead:

       1. `count_fold` - same assoc-list data structure, but one
          `List.fold_left` instead of the indexed `while`.
          This fixes the TRAVERSAL.
       2. `count_map`  - `Map.Make(String)` instead of the assoc list.
          This fixes the CONTAINER.

     Predict the ordering of the three timings before you run the
     harness at the bottom of this file.  Then run it and see whether
     you were right, and by how much.

     PART B - the diagnostic.  Implement

       longest_run : 'a list -> int

     the length of the longest run of consecutive equal elements.

       [1;2;2;3;3;3]  ->  3        []      ->  0
       [5;5;5;1;2;3]  ->  3        [1;2;3] ->  1

     CONSTRAINT (stated so the exercise can do its job): no `ref`, no
     `while`, no `List.nth`, and no recursive function of your own.
     One `List.fold_left` over the list, once.

     Before you write a single line of code, WRITE DOWN THE TYPE OF THE
     ACCUMULATOR.  There is a blank for it below.  That type is the
     entire exercise - the body is four lines once you have it.  The
     accumulator has to carry two different things at the same time:
     what you are in the middle of, and the best you have seen.

   DONE WHEN
     $ bash ../scripts/ocheck.sh unit3_flow.ml
     (run from this directory; ocheck.sh lives in the skill's scripts/)
     prints the line

       ALL 18 CHECKS PASSED - 0 TODO

     and exits 0.  Until then it prints TODO lines naming exactly what
     is still missing, and stays green so you always know the only red
     you see is red you caused.

   RULES
     OCaml 4.14, stdlib only.  Unimplemented functions are
     `failwith "TODO"`; the harness reports those as TODO, not FAIL.

     Note that the only `ref` and the only `while` anywhere in this
     file are inside `count_naive` - the thing you are replacing.
     Everything else, the test harness included, is folds.
   ==================================================================== *)

module SMap = Map.Make (String)

(* ====================================================================
   PART A - the rewrite
   ==================================================================== *)

(* The specimen.  Works.  Passes its checks.  Quadratic three times
   over: `List.length` walks the whole list on every iteration of the
   loop condition, `List.nth` walks i cells to fetch element i, and
   `remove_assoc` rebuilds the table's spine every single word.  In Go,
   `len(xs)` is O(1) and `xs[i]` is pointer arithmetic; the habit is
   free there and ruinous here.  DO NOT MODIFY. *)
let count_naive (lines : string list) : (string * int) list =
  let tbl = ref [] in
  let i = ref 0 in
  while !i < List.length lines do
    let w = List.nth lines !i in
    let cur = try List.assoc w !tbl with Not_found -> 0 in
    tbl := (w, cur + 1) :: List.remove_assoc w !tbl;
    incr i
  done;
  !tbl

(* A.1  Same answer, same data structure, no indexing.
        The accumulator is the table itself.

        Hint you should not need: `List.assoc_opt` exists, and is a
        better move than `try ... with Not_found ->`.  The `try` form
        is correct today and a landmine tomorrow - it catches
        Not_found raised ANYWHERE in the body, so the day someone adds
        a line inside, an unrelated failure silently becomes 0. *)
let count_fold (_lines : string list) : (string * int) list =
  failwith "TODO"

(* A.2  Same answer, better container.  Look at `SMap.update`. *)
let count_map (_lines : string list) : int SMap.t =
  failwith "TODO"

(* ====================================================================
   PART B - the diagnostic

   The accumulator's type is: ____________________________________

   (Write it above.  In words first if that helps: "the accumulator is
   a ..., holding ... and ...".  Only then write the body.)
   ==================================================================== *)

let longest_run (_l : 'a list) : int =
  failwith "TODO"

(* ====================================================================
   Below here is scaffolding.  You should not need to change any of it.
   ==================================================================== *)

(* ---- deterministic input generator (no Random, so runs compare) ---- *)

let nvocab = 64
let vocab = Array.init nvocab (fun k -> "w" ^ string_of_int k)
let gen n = List.init n (fun i -> vocab.((i * 37) mod nvocab))

(* ---- the check harness ---- *)

type outcome = Pass | Fail | Todo

let run_check (name, thunk) =
  match thunk () with
  | true -> Printf.printf "PASS %s\n" name; Pass
  | false -> Printf.printf "FAIL %s\n" name; Fail
  | exception Failure msg when msg = "TODO" ->
      Printf.printf "TODO %s  (not written yet)\n" name; Todo
  | exception e ->
      Printf.printf "FAIL %s  (raised %s)\n" name (Printexc.to_string e);
      Fail

let norm t = List.sort compare t
let sample = [ "the"; "cat"; "sat"; "on"; "the"; "mat"; "the"; "cat" ]
let sample_expected =
  [ ("cat", 2); ("mat", 1); ("on", 1); ("sat", 1); ("the", 3) ]
let bulk = gen 1500

let checks =
  [ (* --- Part A: the specimen.  These pass as shipped. --- *)
    ("naive/sample", fun () -> norm (count_naive sample) = sample_expected);
    ("naive/empty", fun () -> count_naive [] = []);
    ( "naive/total-is-input-length",
      fun () ->
        List.fold_left (fun s (_, c) -> s + c) 0 (count_naive sample)
        = List.length sample );
    (* --- Part A.1: your fold --- *)
    ("fold/sample", fun () -> norm (count_fold sample) = sample_expected);
    ("fold/empty", fun () -> count_fold [] = []);
    ( "fold/agrees-with-naive-on-1500",
      fun () -> norm (count_fold bulk) = norm (count_naive bulk) );
    (* --- Part A.2: your map --- *)
    ("map/sample", fun () -> SMap.bindings (count_map sample) = sample_expected);
    ("map/empty", fun () -> SMap.is_empty (count_map []));
    ( "map/agrees-with-naive-on-1500",
      fun () -> SMap.bindings (count_map bulk) = norm (count_naive bulk) );
    (* --- Part B: longest_run --- *)
    ("longest_run/empty", fun () -> longest_run [] = 0);
    ("longest_run/single", fun () -> longest_run [ 42 ] = 1);
    ("longest_run/all-equal", fun () -> longest_run [ 7; 7; 7; 7 ] = 4);
    ("longest_run/no-repeats", fun () -> longest_run [ 1; 2; 3; 4 ] = 1);
    ("longest_run/run-at-start", fun () -> longest_run [ 5; 5; 5; 1; 2; 3 ] = 3);
    ("longest_run/run-at-end", fun () -> longest_run [ 1; 2; 2; 3; 3; 3 ] = 3);
    ("longest_run/run-in-middle", fun () -> longest_run [ 1; 1; 2; 2; 2; 3; 3 ] = 3);
    ("longest_run/polymorphic", fun () -> longest_run [ "a"; "b"; "b" ] = 2);
    ( "longest_run/1000-elements",
      fun () -> longest_run (List.init 1000 (fun i -> i / 7)) = 7 )
  ]

(* ---- the timing harness ----
   Sys.time () is processor time in seconds.  Pass a word count on the
   command line to change the size:

     $ ocamlc -o unit3_flow.exe unit3_flow.ml && ./unit3_flow.exe 8000

   Do not just read one row.  Run it at n and again at 2n and compare
   the GROWTH, which is the actual finding - the absolute numbers are
   about this machine and nothing else.  One of these three should
   roughly QUADRUPLE when you double n.  The other two should roughly
   double.  Work out which before you run it.

   Second question, once you have the numbers: `count_fold` fixed the
   traversal but kept the assoc list, so it is still O(n * k) in the
   number of DISTINCT words.  This input has 64 distinct words.  What
   happens to the gap between `count_fold` and `count_map` on a real
   log with 50,000 distinct words, and why? *)

let bench_size =
  if Array.length Sys.argv > 1 then int_of_string Sys.argv.(1) else 4000

let time_one name (thunk : unit -> int) =
  match
    (let t0 = Sys.time () in
     let distinct = thunk () in
     let dt = Sys.time () -. t0 in
     (dt, distinct))
  with
  | dt, distinct ->
      Printf.printf "  %-12s %8.4f s   (%d distinct)\n" name dt distinct
  | exception Failure msg when msg = "TODO" ->
      Printf.printf "  %-12s        -     (not written yet)\n" name

let () =
  print_endline "=== checks ===";
  let outcomes =
    List.fold_left (fun acc c -> run_check c :: acc) [] checks
  in

  (* Note the accumulator here: a 3-tuple carrying three counts at
     once.  Same move Part B asks of you, on an easier problem. *)
  let passed, failed, todo =
    List.fold_left
      (fun (p, f, t) -> function
        | Pass -> (p + 1, f, t)
        | Fail -> (p, f + 1, t)
        | Todo -> (p, f, t + 1))
      (0, 0, 0) outcomes
  in
  let total = List.length outcomes in

  Printf.printf "\n=== timing on %d words, %d distinct (Sys.time ()) ===\n"
    bench_size nvocab;
  let words = gen bench_size in
  time_one "count_naive" (fun () -> List.length (count_naive words));
  time_one "count_fold" (fun () -> List.length (count_fold words));
  time_one "count_map" (fun () -> SMap.cardinal (count_map words));

  print_newline ();
  if failed > 0 then begin
    Printf.printf "FAILED - %d of %d checks failed (%d still TODO).\n" failed
      total todo;
    exit 1
  end
  else if todo > 0 then begin
    Printf.printf "%d/%d passed, %d still TODO - not done yet.\n" passed total
      todo;
    (* Non-zero while anything is outstanding, so "exits 0" means the same
       thing in every unit of this course and DONE WHEN stays checkable. *)
    exit 1
  end
  else Printf.printf "ALL %d CHECKS PASSED - 0 TODO\n" total
