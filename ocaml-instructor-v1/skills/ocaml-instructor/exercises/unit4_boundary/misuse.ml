(* ====================================================================
   misuse.ml  —  the grader.  DO NOT EDIT.
   ====================================================================

   Seven things a caller should not be able to do.  Every one of them
   compiles right now, against the `symbol.mli` as shipped.  That is
   the problem: none of these is caught by review reliably, and none of
   them fails until much later, somewhere else, as a wrong name in a
   diagnostic or a silently corrupted table.

   When your narrowed `symbol.mli` is right, ALL SEVEN fail to compile.

   Read this file AFTER you have narrowed the interface, not before.
   It names the answers.  `check.sh` compiles each case on its own —
   OCaml stops at the first error, so they cannot be checked together.
   ==================================================================== *)

(* ===== CASE 1 ===== *)
(* The incremental build cache writes symbol ids to disk and reads them
   back on the next run.  Yesterday's id 3 was "widget".  Today the
   files were compiled in a different order and id 3 is "y".  Nothing
   crashes; a diagnostic just names the wrong identifier. *)
let case1 () =
  let sym = Symbol.of_id 3 in
  print_endline (Symbol.name sym)

(* ===== CASE 2 ===== *)
(* Using the id as an index into a caller's own side table.  It works,
   until the interner starts numbering differently — or is replaced by
   one whose ids are not dense, at which point this reads out of range
   or wastes a megabyte. *)
let case2 () =
  let my_types = Array.make 256 "unknown" in
  let sym = Symbol.intern "x" in
  my_types.(Symbol.id sym) <- "int";
  print_endline my_types.(Symbol.id sym)

(* ===== CASE 3 ===== *)
(* A raw integer used as a symbol.  Here it is a literal; in real code
   it is a loop counter or a file offset that happens to be in scope. *)
let case3 () = print_endline (Symbol.name 7)

(* ===== CASE 4 ===== *)
(* Arithmetic on a symbol: "the next identifier after this one".
   Symbols are not a sequence.  There is no next one. *)
let case4 () =
  let sym = Symbol.intern "x" in
  print_endline (Symbol.name (sym + 1))

(* ===== CASE 5 ===== *)
(* Storing a symbol as an int, because it is one.  This is how a symbol
   escapes into code that has no idea it is holding a symbol. *)
let case5 () =
  let n : int = Symbol.intern "x" in
  Printf.printf "symbol as int: %d\n" n

(* ===== CASE 6 ===== *)
(* A caller writing its own `reset`, between compilation units.  It
   empties the table but leaves every symbol already handed out
   pointing at a name slot that will be overwritten. *)
let case6 () =
  Hashtbl.reset Symbol.table;
  Symbol.next_id := 0

(* ===== CASE 7 ===== *)
(* Calling an internal helper directly, "to pre-size the table before a
   big file".  It doubles the array and nothing else, so it is safe
   today and silently wrong the day `grow` also has to rehash. *)
let case7 () =
  Symbol.grow ();
  Printf.printf "capacity now %d\n" (Array.length !Symbol.names)
