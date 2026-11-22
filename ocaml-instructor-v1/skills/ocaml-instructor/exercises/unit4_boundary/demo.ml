(* ====================================================================
   demo.ml  —  the legitimate callers.  DO NOT EDIT.
   ====================================================================

   Everything here is a use the interner is supposed to support.  It
   compiles today and it must still compile when you are done: if your
   narrowed `symbol.mli` breaks this file, you deleted too much.

   Note what this file needs and why:
     - `Map.Make(Symbol)`     needs `type t` and `compare`
     - `Hashtbl.Make(Symbol)` needs `type t`, `equal` and `hash`
   Both work perfectly well against an ABSTRACT `t`.  A caller does not
   need to know what a symbol is made of in order to sort it or hash it.
   ==================================================================== *)

module SymMap = Map.Make (Symbol)
module SymTbl = Hashtbl.Make (Symbol)

(* A tiny "occurrences" pass: count how often each identifier appears. *)
let tally (idents : string list) : int SymMap.t =
  List.fold_left
    (fun acc s ->
      let sym = Symbol.intern s in
      let n = match SymMap.find_opt sym acc with Some n -> n | None -> 0 in
      SymMap.add sym (n + 1) acc)
    SymMap.empty idents

(* A side table keyed by symbol — the everyday reason interning exists. *)
let types : string SymTbl.t = SymTbl.create 16

let () =
  let source = [ "x"; "print"; "x"; "y"; "print"; "x" ] in
  let counts = tally source in

  print_endline "-- occurrences (in symbol order) --";
  SymMap.iter
    (fun sym n -> Printf.printf "  %-6s %d\n" (Symbol.name sym) n)
    counts;

  (* Interning is idempotent: the same string is always the same symbol. *)
  let a = Symbol.intern "x" and b = Symbol.intern "x" in
  Printf.printf "\nintern \"x\" twice, equal: %b\n" (Symbol.equal a b);

  (* Hash table keyed by an abstract type. *)
  SymTbl.replace types (Symbol.intern "x") "int";
  SymTbl.replace types (Symbol.intern "print") "string -> unit";
  Printf.printf "type of x: %s\n"
    (SymTbl.find types (Symbol.intern "x"));

  (* Look a string up without interning it. *)
  Printf.printf "is \"z\" interned? %b\n" (Symbol.is_interned "z");
  (match Symbol.find "y" with
   | Some sym -> Printf.printf "found \"y\" -> %s\n" (Symbol.name sym)
   | None -> print_endline "no symbol for \"y\"");

  (* The whole table, in creation order. *)
  Printf.printf "\n%d symbols interned: %s\n" (Symbol.count ())
    (String.concat ", " (List.map Symbol.name (Symbol.all ())))
