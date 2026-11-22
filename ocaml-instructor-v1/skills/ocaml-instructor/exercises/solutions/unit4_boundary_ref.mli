(* ====================================================================
   REFERENCE SOLUTION — unit 4, boundary.
   The narrowed symbol.mli.  Copy over exercises/unit4_boundary/symbol.mli
   to verify:  bash exercises/unit4_boundary/check.sh
   ====================================================================

   Sixteen entries in, ten out.  Six deletions and one narrowing:

     type t = int   ->  type t      THE NARROWING
     val table          deleted     internal state
     val names          deleted     internal state
     val next_id        deleted     internal state
     val grow           deleted     internal helper
     val id             deleted     leaks the representation
     val of_id          deleted     THE TRAP: forges a symbol
   ==================================================================== *)

(* A symbol: an interned identifier.  Abstract on purpose — the only
   symbols that exist are the ones [intern] handed out. *)
type t

(* Intern a string: return its existing symbol, or hand out a fresh one.
   [equal (intern s) (intern s)] for any [s]. *)
val intern : string -> t

(* The symbol for a string that has already been interned, or [None].
   Unlike [intern] this never adds anything to the table. *)
val find : string -> t option

(* The string a symbol was interned from. *)
val name : t -> string

(* Equality on symbols.  Cheap: it is an integer comparison underneath. *)
val equal : t -> t -> bool

(* A total order on symbols, so [Map.Make] can key on one.  The order is
   creation order, which is deterministic but not alphabetical; do not
   rely on it for anything a user sees. *)
val compare : t -> t -> int

(* An integer consistent with [equal]: equal symbols hash equally.  The
   value carries no other meaning.  For [Hashtbl.Make]. *)
val hash : t -> int

(* How many distinct strings have been interned so far. *)
val count : unit -> int

(* Whether a string has been interned, without interning it. *)
val is_interned : string -> bool

(* Every symbol interned so far, in the order they were first seen. *)
val all : unit -> t list

(* ====================================================================
   INSTRUCTOR NOTES — not part of the interface.
   ====================================================================

   WHY `of_id` IS THE EXERCISE

   `of_id : int -> t` is the only entry that makes `type t` abstract and
   simultaneously pointless.  Everything else you delete is hygiene.
   This one is load-bearing:

     - With it exported, `type t` can be abstract and the invariant is
       still unenforceable.  A caller writes `Symbol.of_id 3` and holds
       a value the interner never issued.  The type checker is satisfied,
       and `name` then reads a slot that belongs to a different string.
     - It fails LATE and QUIETLY.  Not a crash — index 3 is usually in
       range and usually holds some name.  Just the wrong one, printed in
       an error message, three modules away from the forgery.
     - It is not stupid code.  It exists for a real requirement: the
       incremental build cache has to persist a symbol table.  The doc
       comment is honest about what it does.  That is exactly why it
       survives review.

   The right fix for the requirement it was written for is not a safer
   `of_id`.  It is to persist STRINGS and re-`intern` them on load.  Ids
   are process-local by construction; serialising them is the bug, and
   the deletion is what forces that conversation to happen.

   WHY `id` GOES TOO, AND THE UNCOMFORTABLE THING ABOUT `hash`

   `id : t -> int` cannot forge anything — it only reads.  It goes for a
   different reason: it fixes the representation as a dense int, so the
   implementation is no longer free to change.  Swap in a record with a
   precomputed hash and every caller doing `array.(Symbol.id s)` breaks.

   Now notice: the kept `hash` and the deleted `id` have the IDENTICAL
   type `t -> int`, and in this implementation the identical body
   (`let hash i = i`).  No type checker distinguishes them.  What
   distinguishes them is the promise in the comment: `hash` promises only
   consistency with `equal`, so the implementation may change it freely;
   `id` promises THE index, so it may not.  That is the unit's whole
   point in one pair of lines — the `.mli` is where you decide what is
   true from outside, and some of what you decide there is prose the
   compiler will never check for you.

   If a learner argues `hash` should also go because `hash i = i` leaks
   the index anyway: they are half right and it is a good sign.  Leaking
   BITS is a documentation problem.  Leaking the ability to CONSTRUCT is
   an invariant problem.  Only the second is what abstraction buys.  Also
   note `demo.ml` needs `hash` for `Hashtbl.Make` — deleting it turns the
   argument into a compile error, which settles it.

   WHY THE OTHER FOUR ARE EASY

   `table`, `names`, `next_id`, `grow` are what `ocamlc -i` picks up
   because they are top-level `let`s, not because anyone meant to export
   them.  A learner who deletes only these four has done the paperwork
   and missed the design.  Case 1 is still green for them.

   WHAT ABSTRACTION COSTS HERE: NOTHING

   `Symbol.t` is still an `int` in the generated code — no box, no
   wrapper, `equal` is still integer equality.  And because the `.cmi`
   no longer mentions the representation, changing `type t = int` to a
   record leaves every dependent module's build untouched.
   ==================================================================== *)
