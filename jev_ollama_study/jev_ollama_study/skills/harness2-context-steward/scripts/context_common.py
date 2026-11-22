"""Local, dependency-free primitives shared by the context stewardship commands."""
from __future__ import annotations

import contextlib
import hashlib
import json
import os
import re
import stat
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

VERSION = 1
NAME = "harness2-context-steward"
PROTECTED = {".git", ".ssh", ".aws", ".azure", ".gnupg"}
SECRET = re.compile(
    r"-----BEGIN (?:[A-Z ]*PRIVATE KEY)-----|"
    r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|"
    r"AKIA[A-Z0-9]{16}|sk-(?:proj-)?[A-Za-z0-9_-]{24,})\b"
)


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def digest(value):
    if isinstance(value, str):
        value = value.encode("utf-8")
    return hashlib.sha256(value).hexdigest()


def identity(value):
    return digest(json.dumps(value, sort_keys=True, ensure_ascii=False).encode())


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_bytes(path, data, *, exclusive=False):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    if exclusive and path.exists():
        raise ValueError(f"Refusing to overwrite {path}")
    fd, tmp = tempfile.mkstemp(prefix=".context-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        if exclusive:
            os.link(tmp, path)
            os.unlink(tmp)
        else:
            os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def write_json(path, value, **kw):
    write_bytes(path, (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode(), **kw)


@contextlib.contextmanager
def lock(path):
    """Serialize writers; crash residue is explicit and never silently removed."""
    path = Path(str(path) + ".lock")
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    try:
        os.write(fd, str(os.getpid()).encode())
        os.close(fd)
        yield
    finally:
        path.unlink()


def safe_rel(rel):
    p = PurePosixPath(str(rel))
    if p.is_absolute() or ".." in p.parts or "\\" in str(rel) or not p.parts:
        raise ValueError("Expected a nonempty relative path without traversal")
    return p.as_posix()


def under(root, rel):
    root = Path(root).resolve()
    p = root / safe_rel(rel)
    if not p.resolve().is_relative_to(root):
        raise ValueError("Path leaves the selected root")
    return p


def stable_bytes(path, max_bytes=None):
    """Do not follow links, devices or files that change while being read."""
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    with os.fdopen(os.open(path, flags), "rb") as f:
        before = os.fstat(f.fileno())
        if not stat.S_ISREG(before.st_mode):
            raise ValueError("not a regular file")
        if max_bytes is not None and before.st_size > max_bytes:
            raise ValueError("over configured size limit")
        b = f.read() if max_bytes is None else f.read(max_bytes + 1)
        after = os.fstat(f.fileno())
        if (before.st_ino, before.st_size, before.st_mtime_ns) != (
            after.st_ino, after.st_size, after.st_mtime_ns
        ) or len(b) != after.st_size:
            raise ValueError("file changed during read")
        return b


def secret_text(text):
    return bool(SECRET.search(text))


def sensitive_path(rel):
    """Exclude credential locations before opening source content."""
    parts = PurePosixPath(str(rel).lower()).parts
    return (any(p in PROTECTED or p in {".kube", ".credentials", "credentials"} for p in parts)
            or any(p.startswith(".env") for p in parts)
            or any(p in {"id_rsa", "id_ed25519", ".npmrc", ".pypirc"} for p in parts)
            or any(x in str(rel).lower() for x in ("credentials", "private-key", "private_key"))
            or any(parts[i:i + 2] == (".config", "gcloud") for i in range(len(parts) - 1)))


def git_state(root):
    def git_raw(*args):
        try:
            r = subprocess.run(
                ["git", "-c", "core.fsmonitor=false", "-C", str(root), *args], capture_output=True, timeout=10,
                env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"}, check=False
            )
            return r.stdout if r.returncode == 0 else None
        except (OSError, subprocess.TimeoutExpired):
            return None
    def git(*args):
        value = git_raw(*args)
        return value.decode("utf-8", "replace").strip() if value is not None else None
    top = git("rev-parse", "--show-toplevel")
    raw = git_raw("status", "--porcelain=v1", "-z", "--untracked-files=all", "--", ".")
    # A dirty filename/status alone misses repeated edits to an already-dirty file.
    # Hash bounded regular changed sources without persisting their bodies.
    entries, changed, index = (raw or b"").split(b"\0"), [], 0
    selected = Path(root).resolve()
    while index < len(entries):
        entry = entries[index]
        index += 1
        if len(entry) < 4:
            continue
        rel = os.fsdecode(entry[3:])
        if b"R" in entry[:2] or b"C" in entry[:2]:
            index += 1  # porcelain -z adds the original rename/copy path
        p = Path(top) / rel if top else selected / rel
        if not p.resolve().is_relative_to(selected):
            continue
        item = {"path": rel, "status": entry[:2].decode("ascii", "replace")}
        if sensitive_path(rel):
            item["fingerprint"] = "excluded_sensitive_path"
        elif p.is_symlink():
            item["fingerprint"] = "excluded_symlink"
        elif not p.exists():
            item["fingerprint"] = "missing"
        else:
            try:
                item["sha256"] = digest(stable_bytes(p, 8 * 1024 * 1024))
            except (OSError, ValueError):
                st = p.lstat()
                item.update(fingerprint="metadata_only", size=st.st_size, mtime_ns=st.st_mtime_ns)
        changed.append(item)
    return {
        "root": top,
        "head": git("rev-parse", "HEAD"),
        "branch": git("branch", "--show-current"),
        "status_hash": digest(raw or b""),
        "dirty_content_hash": identity(sorted(changed, key=lambda x: x["path"])),
        "dirty_fingerprint_limits": [x for x in changed if "fingerprint" in x],
    }


def load_manifest(path):
    m = read_json(path)
    if m.get("schema_version") != VERSION:
        raise ValueError("Unsupported manifest schema")
    expected = identity({k: m[k] for k in ("root", "git", "scope", "files", "walk_errors")})
    if expected != m.get("snapshot_id"):
        raise ValueError("Manifest fingerprint mismatch")
    return m


def blob(manifest_path, sha):
    if not re.fullmatch(r"[0-9a-f]{64}", sha):
        raise ValueError("Invalid content hash")
    b = stable_bytes(Path(manifest_path).parent / "blobs" / (sha + ".md"))
    if digest(b) != sha:
        raise ValueError("Snapshot blob was modified")
    return b


def validate_ref(m, ref):
    path = safe_rel(ref["path"])
    entry = next((f for f in m["files"] if f["path"] == path), None)
    if not entry or entry.get("sha256") != ref.get("sha256") or entry["status"] != "indexed":
        raise ValueError(f"Evidence is not in this snapshot: {path}")
    start, end = ref.get("start_line", 1), ref.get("end_line", entry["lines"])
    if type(start) is not int or type(end) is not int or not 1 <= start <= end <= entry["lines"]:
        raise ValueError(f"Invalid evidence lines for {path}")
    return entry


def check_refs_live(m, refs):
    for ref in refs:
        if ref.get("deleted"):
            previous = load_manifest(ref["previous_manifest"])
            if previous["repo_id"] != m["repo_id"]:
                raise ValueError("Deleted evidence belongs to another worktree")
            validate_ref(previous, ref)
            if under(m["root"], ref["path"]).exists():
                raise ValueError("A deleted source reappeared; rebuild the questions")
            continue
        validate_ref(m, ref)
        p = under(m["root"], ref["path"])
        if p.is_symlink() or digest(stable_bytes(p)) != ref["sha256"]:
            raise ValueError(f"Source changed; rescan before proceeding: {ref['path']}")


def finish(main):
    try:
        main()
    except (ValueError, OSError, KeyError, json.JSONDecodeError) as e:
        raise SystemExit(f"error: {e}") from e
