#!/usr/bin/env bash
# ocaml_env.sh — report which OCaml toolchain is usable here, and what it can prove.
#
# Run this once at the start of a teaching session. The output tells you two things:
#   1. Whether you can actually run code (if not, say so before teaching, don't bluff)
#   2. Which language features this compiler can demonstrate (effects and domains
#      need 5.x; on 4.14 you can explain them but you cannot show them working)
#
# Usage:
#   ocaml_env.sh            # report only
#   ocaml_env.sh --install  # try to get a toolchain if none is present

set -uo pipefail

INSTALL=0
[ "${1:-}" = "--install" ] && INSTALL=1

have() { command -v "$1" >/dev/null 2>&1; }

try_install() {
  echo "-- no compiler found; attempting install --"
  # opam is the real answer (gets current OCaml 5.x + libraries), but it needs
  # network access to opam.ocaml.org, which many sandboxes block. Try it, then
  # fall back to the distro package, which is old but is a working compiler.
  if have opam; then
    echo "opam present; trying a switch (this is slow, and needs network)"
    opam init -y --disable-sandboxing >/dev/null 2>&1
    eval "$(opam env 2>/dev/null)" || true
    have ocamlfind || opam install -y dune >/dev/null 2>&1 || true
  fi
  if ! have ocaml; then
    if have apt-get; then
      sudo apt-get install -y ocaml-nox ocaml-dune >/dev/null 2>&1 \
        || sudo apt-get install -y ocaml-nox >/dev/null 2>&1 || true
    elif have brew; then
      brew install ocaml dune >/dev/null 2>&1 || true
    fi
  fi
}

if ! have ocaml && [ "$INSTALL" = "1" ]; then try_install; fi

echo "=== OCaml environment ==="

if ! have ocaml; then
  cat <<'EOF'
compiler:   NOT FOUND
verdict:    cannot run or typecheck code in this environment

What to do: teach from knowledge, but say plainly that examples are unverified,
and give the learner the install commands so they can run things themselves:

  # macOS / Linux
  bash -c "sh <(curl -fsSL https://opam.ocaml.org/install.sh)"
  opam init -y && eval $(opam env)
  opam switch create 5.3.0 ocaml-base-compiler.5.3.0
  eval $(opam env)
  opam install dune utop ocaml-lsp-server ocamlformat

  # Windows (PowerShell)
  winget install Git.Git OCaml.opam
  opam init   # choose option 1 when asked about Unix support
EOF
  exit 0
fi

OCV=$(ocaml -version 2>/dev/null | grep -oE '[0-9]+\.[0-9]+\.[0-9]+' | head -1)
MAJOR=${OCV%%.*}
REST=${OCV#*.}; MINOR=${REST%%.*}

printf 'compiler:   ocaml %s (%s)\n' "$OCV" "$(command -v ocaml)"
for t in ocamlc ocamlopt ocamlfind dune opam utop ocamlformat ocamllsp; do
  if have "$t"; then
    v=$("$t" --version 2>/dev/null | head -1)
    [ -z "$v" ] && v="present"
    printf '%-11s %s\n' "$t:" "$v"
  else
    printf '%-11s -\n' "$t:"
  fi
done

echo
echo "-- what this compiler can demonstrate --"
cap() { printf '  %-26s %s\n' "$1" "$2"; }
cap "variants / records / GADTs" "yes"
cap "modules, functors, .mli"    "yes"
cap "Dynarray (5.2+)"            "$([ "$MAJOR" -ge 5 ] && [ "$MINOR" -ge 2 ] 2>/dev/null && echo yes || echo "no — stdlib too old")"
if [ "$MAJOR" -ge 5 ]; then
  cap "Domain (parallelism)"     "yes"
  cap "Effect handlers"          "$([ "$MINOR" -ge 3 ] && echo "yes, incl. '| effect P, k ->' syntax" || echo "yes, but only the Effect.Deep record form")"
  cap "List.map tail-recursive"  "yes (TRMC since 5.1)"
else
  cap "Domain (parallelism)"     "NO — 4.x is single-domain"
  cap "Effect handlers"          "NO — 5.0+ only"
  cap "List.map tail-recursive"  "no — overflows on huge lists (fixed in 5.1)"
fi
if have opam && opam list --installed --short 2>/dev/null | grep -qx eio; then
  cap "Eio" "installed"
else
  cap "Eio / Lwt / Base" "not installed — stdlib-only examples"
fi

echo
if have dune; then
  echo "verdict:    can typecheck, run, and build dune projects. Verify your code."
else
  echo "verdict:    can typecheck and run single files (ocheck.sh). No dune —"
  echo "            teach single-file examples, or install dune before project work."
fi
if [ "$MAJOR" -lt 5 ]; then
  echo "caution:    this is OCaml 4.x. Anything you say about effects, domains,"
  echo "            or 5.x stdlib additions is UNVERIFIED here — label it as such."
fi
