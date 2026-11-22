(* The server skeleton.  Reads Content-Length framed messages on stdin,
   logs what kind each one is, and exits at EOF.  With no input it runs a
   short demo so that `dune exec bin/main.exe` shows something.

   Both spellings are qualified now, and that is the point:

     Mcp.Frame.parse_header  — was `Frame.parse_header` while frame.ml
                               was a module of THIS executable
     Mcp.Message.kind        — always was, message.ml was always in the lib

   Moving the file changed the name every caller has to use. *)

let read_frame ic =
  match input_line ic with
  | exception End_of_file -> None
  | line -> (
      match Mcp.Frame.parse_header line with
      | None -> Some (Error ("bad header: " ^ String.escaped line))
      | Some len ->
          (* skip the blank line, then read exactly [len] bytes *)
          (try ignore (input_line ic) with End_of_file -> ());
          let buf = Bytes.create len in
          let got = input ic buf 0 len in
          Some (Ok (Bytes.sub_string buf 0 got)))

let demo () =
  let msg =
    Mcp.Message.Request { id = "1"; meth = "tools/list"; params = None }
  in
  Printf.printf "kind          : %s\n" (Mcp.Message.kind msg);
  Printf.printf "expects_reply : %b\n" (Mcp.Message.expects_reply msg);
  let framed = Mcp.Frame.encode {|{"jsonrpc":"2.0","id":"1"}|} in
  Printf.printf "framed        : %s\n" (String.escaped framed);
  Printf.printf "header parses : %s\n"
    (match Mcp.Frame.parse_header (Mcp.Frame.header_line framed) with
     | Some n -> string_of_int n ^ " bytes"
     | None -> "FAILED")

let rec serve ic =
  match read_frame ic with
  | None -> ()
  | Some (Error e) -> prerr_endline e
  | Some (Ok body) ->
      Printf.printf "received %d bytes: %s\n%!" (String.length body) body;
      serve ic

let () =
  (* stdlib only: no Unix.isatty here, so the mode is an argument. *)
  if Array.length Sys.argv > 1 && Sys.argv.(1) = "--serve" then serve stdin
  else demo ()
