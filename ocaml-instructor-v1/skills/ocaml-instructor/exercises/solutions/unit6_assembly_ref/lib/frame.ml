(* ====================================================================
   frame.ml  —  Content-Length framing for MCP over stdio.
   ====================================================================

   MCP over a pipe uses the same framing as LSP: a header block, a blank
   line, then exactly that many bytes of body.

       Content-Length: 42\r\n
       \r\n
       {"jsonrpc":"2.0","id":"1","method":"ping"}

   The line endings are CRLF, which is the entire reason this module is
   worth testing: read a line with `input_line` and the `\r` is still on
   the end of it.  `int_of_string " 42\r"` is None, and the server hangs
   waiting for a body it never decided to read.

   ------------------------------------------------------------------
   This file used to live in bin/, where nothing could test it.  Not one
   character of it changed on the way here: the move is the whole fix.
   Its name did change, though — it is `Mcp.Frame` now, to everyone
   outside this directory.
   ------------------------------------------------------------------ *)

let prefix = "Content-Length:"

(* Parse one header line into a byte count.

   Returns None for any line that is not a well-formed Content-Length
   header: a different header, a missing or non-numeric value, or a
   negative count.  Tolerates the optional space after the colon and a
   trailing CR. *)
let parse_header (line : string) : int option =
  if not (String.starts_with ~prefix line) then None
  else
    let n = String.length prefix in
    let value = String.trim (String.sub line n (String.length line - n)) in
    match int_of_string_opt value with
    | Some len when len >= 0 -> Some len
    | Some _ | None -> None

(* Frame a body for the wire.  Inverse of [parse_header] on the first
   line of the result. *)
let encode (body : string) : string =
  Printf.sprintf "Content-Length: %d\r\n\r\n%s" (String.length body) body

(* The first line of a framed message, CR and all. *)
let header_line (framed : string) : string =
  match String.index_opt framed '\n' with
  | None -> framed
  | Some i -> String.sub framed 0 i
