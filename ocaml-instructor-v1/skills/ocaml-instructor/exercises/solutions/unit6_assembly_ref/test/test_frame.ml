(* ====================================================================
   test_frame.ml  —  the test that forced the extraction.
   ====================================================================

   Same harness as test_message.ml, copied. stdlib only.

   `Mcp.Frame`, not `Frame`: frame.ml now lives in `(library (name mcp))`
   and dune wraps a library's modules under a module named after it.
   ==================================================================== *)

let failures = ref 0

let check name cond =
  if not cond then begin
    incr failures;
    Printf.printf "  FAIL  %s\n" name
  end

let done_ label =
  if !failures = 0 then Printf.printf "%s: ok\n" label
  else begin
    Printf.printf "%s: %d failure(s)\n" label !failures;
    exit 1
  end

open Mcp.Frame

let () =
  (* --- accepted --- *)
  check "plain header" (parse_header "Content-Length: 42" = Some 42);
  check "no space after the colon" (parse_header "Content-Length:42" = Some 42);
  check "extra spaces" (parse_header "Content-Length:   42" = Some 42);
  check "zero is a legal length" (parse_header "Content-Length: 0" = Some 0);

  (* --- the CRLF case: this is why the module exists ---
     `input_line` splits on '\n' and leaves the '\r' behind. A parser
     that only strips spaces returns None here and the server stalls
     waiting for a body it never decided to read. *)
  check "trailing CR from a CRLF line"
    (parse_header "Content-Length: 42\r" = Some 42);
  check "trailing CR with no space"
    (parse_header "Content-Length:42\r" = Some 42);

  (* --- rejected --- *)
  check "a negative length is not a length"
    (parse_header "Content-Length: -1" = None);
  check "non-numeric value" (parse_header "Content-Length: abc" = None);
  check "empty value" (parse_header "Content-Length:" = None);
  check "a different header" (parse_header "Content-Type: text/plain" = None);
  check "the body, not a header" (parse_header {|{"jsonrpc":"2.0"}|} = None);

  (* --- encode is the inverse on the first line --- *)
  let body = {|{"jsonrpc":"2.0","id":"1"}|} in
  let framed = encode body in
  check "encode announces the byte length"
    (parse_header (header_line framed) = Some (String.length body));
  check "encode emits CRLF, not LF"
    (String.length framed = String.length body + String.length "Content-Length: 26\r\n\r\n");
  check "round trip on an empty body"
    (parse_header (header_line (encode "")) = Some 0);

  done_ "frame"
