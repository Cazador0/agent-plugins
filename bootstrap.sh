#!/usr/bin/env bash
# Bootstrap an agent-plugins checkout: install Git LFS if needed, initialize it,
# and replace LFS pointer files with their real media content.
set -euo pipefail

readonly LFS_HEADER='version https://git-lfs.github.com/spec/v1'

log()  { printf '==> %s\n' "$*"; }
warn() { printf '!!  %s\n' "$*" >&2; }
die()  { printf 'ERROR: %s\n' "$*" >&2; exit 1; }

usage() {
  cat <<'USAGE'
Usage: bash bootstrap.sh [OPTION]

  (none)      Install Git LFS if missing, initialize filters/hooks, and
              download every LFS object for the current checkout.
  --verify    Only check that no tracked LFS file is still an unresolved
              pointer stub. Exits 1 if any are found. Does not need git-lfs.
  -h, --help  Show this help.

Run from anywhere inside the repo. `make setup` is the usual entry point.
USAGE
}

ensure_git_lfs() {
  if command -v git-lfs >/dev/null 2>&1 && git lfs version >/dev/null 2>&1; then
    log "Git LFS already installed: $(git lfs version)"
    return
  fi

  log "Git LFS not found; installing..."
  case "$(uname -s)" in
    Darwin)
      command -v brew >/dev/null 2>&1 \
        || die "Homebrew is needed to auto-install Git LFS. Get it at https://brew.sh or install manually: https://git-lfs.com"
      brew install git-lfs
      ;;
    Linux)
      install_linux
      ;;
    MINGW*|MSYS*|CYGWIN*)
      install_windows
      ;;
    *)
      die "Unsupported OS '$(uname -s)'. Install Git LFS manually: https://git-lfs.com"
      ;;
  esac

  command -v git-lfs >/dev/null 2>&1 \
    || die "git-lfs is still not on PATH. Reopen your shell and re-run this script."
  log "Installed: $(git lfs version)"
}

install_linux() {
  local sudo=''
  if [ "$(id -u)" -ne 0 ] && command -v sudo >/dev/null 2>&1; then
    sudo='sudo'
  fi
  if command -v apt-get >/dev/null 2>&1; then
    $sudo apt-get update -qq || warn "apt-get update failed; attempting install anyway"
    $sudo apt-get install -y -qq git-lfs
  elif command -v dnf >/dev/null 2>&1; then
    $sudo dnf install -y git-lfs
  elif command -v yum >/dev/null 2>&1; then
    $sudo yum install -y git-lfs
  elif command -v pacman >/dev/null 2>&1; then
    $sudo pacman -S --noconfirm git-lfs
  elif command -v apk >/dev/null 2>&1; then
    $sudo apk add --no-cache git-lfs
  elif command -v zypper >/dev/null 2>&1; then
    $sudo zypper --non-interactive install git-lfs
  elif command -v brew >/dev/null 2>&1; then
    brew install git-lfs
  else
    die "No supported package manager found. Install Git LFS manually: https://git-lfs.com"
  fi
}

install_windows() {
  if command -v winget >/dev/null 2>&1; then
    winget install --id GitHub.git-lfs --accept-source-agreements --accept-package-agreements
  elif command -v choco >/dev/null 2>&1; then
    choco install git-lfs -y
  else
    die "Install Git LFS manually: https://git-lfs.com"
  fi
}

is_pointer() {
  local path=$1
  [ -f "$path" ] || return 1
  head -c "${#LFS_HEADER}" < "$path" 2>/dev/null \
    | cmp -s - <(printf '%s' "$LFS_HEADER")
}

verify() {
  local total=0 stubs=0 path _attr val
  while IFS= read -r -d '' path \
     && IFS= read -r -d '' _attr \
     && IFS= read -r -d '' val; do
    [ "$val" = 'lfs' ] || continue
    total=$((total + 1))
    if is_pointer "$path"; then
      warn "pointer stub: $path"
      stubs=$((stubs + 1))
    elif [ ! -f "$path" ]; then
      warn "missing file: $path"
      stubs=$((stubs + 1))
    fi
  done < <(git ls-files -z | git check-attr -z --stdin filter)

  [ "$total" -gt 0 ] || die "No LFS-tracked files found; is .gitattributes present?"
  [ "$stubs" -eq 0 ] || die "$stubs of $total LFS files are still pointers. Re-run 'make setup'."
  log "Verified: all $total LFS files have real content."
}

case "${1:-}" in
  -h|--help) usage; exit 0 ;;
esac

command -v git >/dev/null 2>&1 || die "git is required."
git rev-parse --is-inside-work-tree >/dev/null 2>&1 \
  || die "Run this from inside the agent-plugins checkout."
cd "$(git rev-parse --show-toplevel)"

case "${1:-}" in
  --verify) verify; exit 0 ;;
  '')       ;;
  *)        usage >&2; die "Unknown option: $1" ;;
esac

ensure_git_lfs
log "Initializing Git LFS filters and hooks..."
git lfs install
log "Downloading LFS media (first run transfers ~261 MB)..."
git lfs pull
verify
log "Setup complete. Run 'make help' for other targets."
