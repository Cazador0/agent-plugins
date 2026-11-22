(* ═══════════════════════════════════════════════════════════════════════
   UNIT 2 · TOTALITY     Case: adding a syntax node
                               (Flow — Meta's JavaScript type checker)
   ═══════════════════════════════════════════════════════════════════════

   THE SITUATION.  Below is a small expression language and its four
   consumers: an evaluator, a printer, a node counter, and a simplifier.
   Flow has exactly this shape at a hundred times the size — dozens of node
   kinds, matched on in the parser, the printer, the checker, and several
   analyses.  The language is about to gain a node.  In a dynamically typed
   codebase, finding every place that must change is grep, judgement, and
   hope.  Here it is supposed to be a worklist the compiler hands you.

   ───────────────────────────────────────────────────────────────────────
   THE TASK.  Add subtraction to the language.

     1. Add   | Sub of expr * expr   to `type expr`.
     2. Compile.  Fix every site the compiler names, until it is quiet.
     3. Uncomment the PART B block near the bottom, and run again.

   Sub's semantics, spelled out so the checks are unambiguous:

     eval        eval env a - eval env b
     show        "(" ^ show a ^ " - " ^ show b ^ ")"   (Add's rule, with " - ")
     size        one node, two children
     simplify    simplify BOTH children first, then
                   x            - Lit 0   ->  x
                   Lit m        - Lit n   ->  Lit (m - n)
                   otherwise              ->  Sub (sa, sb)

   Do not edit the checks.  They are the specification.

   DONE WHEN
     `bash /home/claude/ocaml-instructor/scripts/ocheck.sh unit2_totality.ml`
     prints no warnings between "--- typecheck ---" and "(typechecks)", AND
     the run's last line is  `unit2: all 17 checks passed`  with exit 0.
   ═══════════════════════════════════════════════════════════════════════ *)


(* ---- 1. THE TYPE ----------------------------------------------------- *)

type expr =
  | Lit of int                  (* 42            *)
  | Var of string               (* x             *)
  | Add of expr * expr          (* a + b         *)
  | Mul of expr * expr          (* a * b         *)
  | Neg of expr                 (* -a            *)


(* ---- 2. FOUR CONSUMERS ----------------------------------------------- *)

exception Unbound of string

(* (a) the evaluator *)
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

(* (b) the pretty-printer — fully parenthesised, no precedence games *)
let rec show e =
  match e with
  | Lit n -> string_of_int n
  | Var x -> x
  | Add (a, b) -> "(" ^ show a ^ " + " ^ show b ^ ")"
  | Mul (a, b) -> "(" ^ show a ^ " * " ^ show b ^ ")"
  | Neg a -> "-" ^ show a

(* (c) the node counter.  The optimiser uses this as a budget check: a
   rewrite that makes the tree bigger than it started gets rejected. *)
let rec size e =
  match e with
  | Add (a, b) -> 1 + size a + size b
  | Mul (a, b) -> 1 + size a + size b
  | Neg a -> 1 + size a
  | _ -> 1                      (* Lit and Var are leaves *)

(* (d) the simplifier — constant folding and identity elimination *)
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

(* PART A — the language as shipped.  These pass before you touch anything. *)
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


(* ══ PART B ══ UNCOMMENT FROM THE LINE BELOW ════════════════════════════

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

   ══ TO THE LINE ABOVE ══════════════════════════════════════════════ *)


let () = finish ()
