(* ====================================================================
   UNIT 3 - FLOW.   REFERENCE SOLUTION for unit3_flow.ml
   Do not hand this to the learner until after they have shipped
   their own.  OCaml 4.14, stdlib only.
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
let count_fold (lines : string list) : (string * int) list =
  List.fold_left
    (fun tbl w ->
      let cur = Option.value (List.assoc_opt w tbl) ~default:0 in
      (w, cur + 1) :: List.remove_assoc w tbl)
    [] lines

(* A.2  Same answer, better container.  Look at `SMap.update`. *)
let count_map (lines : string list) : int SMap.t =
  List.fold_left
    (fun m w ->
      SMap.update w (function None -> Some 1 | Some n -> Some (n + 1)) m)
    SMap.empty lines

(* ====================================================================
   PART B - the diagnostic

   Solved below.  The accumulator's type is spelled out in full at the
   function, because that type is the whole lesson.
   ==================================================================== *)

(* The accumulator's type is:   'a option * int * int
                                 |         |     |
     the previous element -------+         |     |
     (option, so that "nothing yet" is     |     |
      a legal state and [] needs no        |     |
      special case)                        |     |
     length of the run I am in the --------+     |
     middle of                                   |
     the longest run seen so far ----------------+

   That type IS the exercise.  Once it is written down the body is
   forced: for each element, either it extends the current run or it
   starts a new one of length 1; `best` is the running max.  Nothing
   about "accumulator" says it has to be the answer - it has to be
   everything you need to keep going, and the answer is projected out
   of it at the end. *)
let longest_run (l : 'a list) : int =
  let _, _, best =
    List.fold_left
      (fun (prev, cur, best) x ->
        let cur = match prev with Some p when p = x -> cur + 1 | _ -> 1 in
        (Some x, cur, max best cur))
      (None, 0, 0) l
  in
  best

(* Variant, for the conversation about which accumulator to pick.
   Peeling the head off first removes the option, at the price of a
   special case for [] and a slightly less obvious base value. *)
let longest_run_alt (l : 'a list) : int =
  match l with
  | [] -> 0
  | x0 :: rest ->
      let _, _, best =
        List.fold_left
          (fun (prev, cur, best) x ->
            let cur = if x = prev then cur + 1 else 1 in
            (x, cur, max best cur))
          (x0, 1, 1) rest
      in
      best

(* Why not fold_right?  Two reasons, and the learner should be able to
   give both.  (1) fold_right on the stdlib list is not tail-recursive
   on 4.14, so it builds a stack frame per element and blows up on a
   long list where fold_left will not.  (2) More basic: fold_right
   hands you elements from the right, so "the run I am in the middle
   of" would be a run counted backwards.  It is expressible - the
   answer is symmetric here - but you would be fighting the direction
   of the data for no gain.  Reach for fold_left by default; reach for
   fold_right when you are BUILDING a list and want to keep its
   order. *)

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
      fun () -> longest_run (List.init 1000 (fun i -> i / 7)) = 7 );
    (* 19th check, present only in the reference: the two accumulator
       designs must agree everywhere.  The learner's file has 18. *)
    ( "longest_run_alt/agrees-with-longest_run",
      fun () ->
        List.for_all
          (fun xs -> longest_run_alt xs = longest_run xs)
          [ []; [ 1 ]; [ 7; 7; 7; 7 ]; [ 1; 2; 3; 4 ]; [ 5; 5; 5; 1; 2; 3 ];
            [ 1; 2; 2; 3; 3; 3 ]; [ 1; 1; 2; 2; 2; 3; 3 ];
            List.init 1000 (fun i -> i / 7) ] )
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
