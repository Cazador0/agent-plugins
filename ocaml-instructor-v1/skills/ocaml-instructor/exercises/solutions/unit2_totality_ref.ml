(* ═══════════════════════════════════════════════════════════════════════
   UNIT 2 · TOTALITY — REFERENCE SOLUTION
   Completed form of exercises/unit2_totality.ml.  Sub has been added and
   all four consumers updated, including the one the compiler never
   mentioned.  Instructor notes are at the bottom.
   ═══════════════════════════════════════════════════════════════════════ *)


(* ---- 1. THE TYPE ----------------------------------------------------- *)

type expr =
  | Lit of int                  (* 42            *)
  | Var of string               (* x             *)
  | Add of expr * expr          (* a + b         *)
  | Mul of expr * expr          (* a * b         *)
  | Neg of expr                 (* -a            *)
  | Sub of expr * expr          (* a - b   <- the new node *)


(* ---- 2. FOUR CONSUMERS ----------------------------------------------- *)

exception Unbound of string

(* (a) the evaluator — the compiler named this site *)
let rec eval env e =
  match e with
  | Lit n -> n
  | Var x ->
      (match List.assoc_opt x env with
       | Some v -> v
       | None -> raise (Unbound x))
  | Add (a, b) -> eval env a + eval env b
  | Mul (a, b) -> eval env a * eval env b
  | Neg a -> - (eval env a)
  | Sub (a, b) -> eval env a - eval env b

(* (b) the pretty-printer — the compiler named this site *)
let rec show e =
  match e with
  | Lit n -> string_of_int n
  | Var x -> x
  | Add (a, b) -> "(" ^ show a ^ " + " ^ show b ^ ")"
  | Mul (a, b) -> "(" ^ show a ^ " * " ^ show b ^ ")"
  | Neg a -> "-" ^ show a
  | Sub (a, b) -> "(" ^ show a ^ " - " ^ show b ^ ")"

(* (c) the node counter.  The compiler did NOT name this site: the shipped
   version ended in `| _ -> 1`, which quietly classified every future
   constructor as a leaf.  The fix is not "add a Sub arm" — it is to delete
   the catch-all so that the next constructor cannot slip through either. *)
let rec size e =
  match e with
  | Lit _ | Var _ -> 1
  | Neg a -> 1 + size a
  | Add (a, b) | Mul (a, b) | Sub (a, b) -> 1 + size a + size b

(* (d) the simplifier — the compiler named this site *)
let rec simplify e =
  match e with
  | Lit _ | Var _ -> e
  | Add (a, b) ->
      (match simplify a, simplify b with
       | Lit 0, s | s, Lit 0 -> s
       | Lit m, Lit n -> Lit (m + n)
       | sa, sb -> Add (sa, sb))
  | Mul (a, b) ->
      (match simplify a, simplify b with
       | Lit 0, _ | _, Lit 0 -> Lit 0
       | Lit 1, s | s, Lit 1 -> s
       | Lit m, Lit n -> Lit (m * n)
       | sa, sb -> Mul (sa, sb))
  | Neg a ->
      (match simplify a with
       | Lit n -> Lit (-n)
       | Neg inner -> inner
       | s -> Neg s)
  | Sub (a, b) ->
      (match simplify a, simplify b with
       | s, Lit 0 -> s
       | Lit m, Lit n -> Lit (m - n)
       | sa, sb -> Sub (sa, sb))


(* ---- 3. SELF-CHECK HARNESS (no external test library) ---------------- *)

let checks = ref 0
let failures = ref 0

let record name ok detail =
  incr checks;
  if ok then Printf.printf "PASS %s\n" name
  else begin
    incr failures;
    Printf.printf "FAIL %s   %s\n" name detail
  end

let check_int name ~expect got =
  record name (got = expect) (Printf.sprintf "expected %d, got %d" expect got)

let check_str name ~expect got =
  record name (String.equal got expect)
    (Printf.sprintf "expected %S, got %S" expect got)

let finish () =
  if !failures = 0 then Printf.printf "unit2: all %d checks passed\n" !checks
  else begin
    Printf.printf "unit2: %d of %d checks FAILED\n" !failures !checks;
    exit 1
  end


(* ---- 4. CHECKS ------------------------------------------------------- *)

let () = print_endline "unit2: ready"

(* PART A — the language as shipped *)
let () =
  let e1 = Add (Lit 2, Mul (Lit 3, Var "x")) in     (* 2 + (3 * x)     *)
  let e_neg = Neg (Add (Lit 1, Var "z")) in         (* -(1 + z)        *)
  check_int "eval/poly"       ~expect:17 (eval [ ("x", 5) ] e1);
  check_int "eval/neg"        ~expect:(-12) (eval [] (Neg (Mul (Lit 3, Lit 4))));
  check_str "show/poly"       ~expect:"(2 + (3 * x))" (show e1);
  check_str "show/neg"        ~expect:"-(1 + z)" (show e_neg);
  check_int "size/poly"       ~expect:5 (size e1);
  check_int "size/neg"        ~expect:4 (size e_neg);
  check_str "simplify/add0"   ~expect:"y" (show (simplify (Add (Lit 0, Var "y"))));
  check_str "simplify/mul1"   ~expect:"5"
    (show (simplify (Mul (Lit 1, Add (Lit 2, Lit 3)))));
  check_str "simplify/negneg" ~expect:"4" (show (simplify (Neg (Neg (Lit 4)))))

(* PART B — the new node *)
let () =
  let e2 = Sub (Lit 10, Add (Var "x", Lit 1)) in    (* 10 - (x + 1)    *)
  let e3 = Add (Var "y", Sub (Lit 7, Lit 2)) in     (* y + (7 - 2)     *)
  check_int "eval/sub"          ~expect:5 (eval [ ("x", 4) ] e2);
  check_int "eval/sub_nested"   ~expect:6 (eval [ ("y", 1) ] e3);
  check_str "show/sub"          ~expect:"(10 - (x + 1))" (show e2);
  check_str "show/sub_nested"   ~expect:"(y + (7 - 2))" (show e3);
  check_int "size/sub"          ~expect:5 (size e2);
  check_int "size/sub_nested"   ~expect:5 (size e3);
  check_str "simplify/sub_zero" ~expect:"x"
    (show (simplify (Sub (Add (Var "x", Lit 0), Lit 0))));
  check_str "simplify/sub_fold" ~expect:"5" (show (simplify (Sub (Lit 9, Lit 4))))

let () = finish ()


(* ═══════════════════════════════════════════════════════════════════════
   INSTRUCTOR NOTES

   1. THE WORKLIST.  Adding `| Sub of expr * expr` produces Warning 8 three
      times — eval, show, simplify — each ending with a constructed
      counterexample, `Sub (_, _)`.  The compiler did not say "something is
      wrong"; it enumerated the work.  Read the last two lines of a
      diagnostic aloud; that is the lesson.

   2. THE SILENCE.  `size` shipped with `| _ -> 1` and a comment saying
      "Lit and Var are leaves".  That comment was true when it was written
      and false the moment a constructor was added.  The site compiled
      clean, and both size assertions failed at runtime:

        FAIL size/sub          expected 5, got 1
        FAIL size/sub_nested   expected 5, got 3

      Two different wrong answers, so it is not a constant offset — the
      error is proportional to how much tree got swallowed.  A learner who
      only ran the compiler shipped this.

   3. THE NUANCE — not every default arm is a catch-all.  `simplify` ends
      its inner matches with `| sa, sb -> Add (sa, sb)` and `| s -> Neg s`.
      Those are safe, and they stayed correct when Sub arrived.  The
      difference is what the arm claims:

        safe       "no rewrite rule fired, so rebuild the node" — total by
                   construction, true of any constructor that ever exists
        dangerous  "anything else is a leaf" — a claim about the current
                   constructor set, silently falsified by the next commit

      So the rule is not "never write `_`".  It is: never let `_` stand in
      for constructors you could have named.  When the arm encodes a fact
      about which constructors exist, name them and let Warning 8 guard it.

   4. MAKE IT NON-NEGOTIABLE.  The checkpoint for this unit is that the
      learner promotes the warning to an error in their own build:

        (executable
         (name ast)
         (flags (:standard -warn-error +8)))

      Once Warning 8 is fatal, `| _ ->` is the only way to reintroduce this
      bug, and it becomes a thing you have to argue for in review rather
      than something that happens by default.
   ═══════════════════════════════════════════════════════════════════════ *)
