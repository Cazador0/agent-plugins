(* ====================================================================
   symbol.mli  —  THIS IS THE FILE YOU EDIT.  It is the whole exercise.
   ====================================================================

   How this file got here: someone ran

       $ ocamlc -i symbol.ml > symbol.mli

   pasted the output, added a doc comment to each line, and shipped it.
   That is a bootstrap, not a design.  `ocamlc -i` tells you what you
   wrote; it cannot tell you what you meant.  Everything the module
   happens to define is public here, including things that exist only
   because the implementation needed them.

   Delete what should not be public, and narrow `type t`.
   ==================================================================== *)

(* A symbol: an interned identifier. *)
type t = int

(* String -> id.  Every interned string appears here exactly once. *)
val table : (string, int) Hashtbl.t

(* id -> string.  Grows by doubling; only the first [!next_id] slots
   are meaningful. *)
val names : string array ref

(* The id that will be handed to the next new string. *)
val next_id : int ref

(* Double the capacity of [names], preserving its contents. *)
val grow : unit -> unit

(* Intern a string: return its existing symbol, or hand out a fresh one.
   [intern s == intern s] for any [s]. *)
val intern : string -> t

(* The symbol for a string that has already been interned, or [None].
   Unlike [intern] this never adds anything to the table. *)
val find : string -> t option

(* The string a symbol was interned from. *)
val name : t -> string

(* Equality on symbols.  Cheap: it is an integer comparison. *)
val equal : t -> t -> bool

(* A total order on symbols, so [Map.Make] can key on one. *)
val compare : t -> t -> int

(* An integer consistent with [equal]: equal symbols hash equally.
   The value carries no other meaning.  For [Hashtbl.Make]. *)
val hash : t -> int

(* How many distinct strings have been interned so far. *)
val count : unit -> int

(* Whether a string has been interned, without interning it. *)
val is_interned : string -> bool

(* Every symbol interned so far, in the order they were first seen. *)
val all : unit -> t list

(* The numeric id of a symbol, for writing to the build cache file. *)
val id : t -> int

(* The symbol with a given numeric id, for reading a build cache file
   back in. *)
val of_id : int -> t
