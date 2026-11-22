#!/usr/bin/env python3
"""Check templates against the prompt-forge template standard (references/template-standard.md).

Usage: python3 scripts/lint_templates.py [paths...]   (default: every file in templates/)
Exit code 0 when every file passes, 1 otherwise. Stdlib only.
"""
import re
import sys
from pathlib import Path

REQUIRED_KEYS = ["template", "version", "artifact", "use_when", "variables"]
META_TOKENS = {"VARIABLE", "VARIABLES"}  # used when a template talks about variables in general
FILLER = ["world-class", "leverage", "robust", "seamless", "comprehensive",
          "best practices", "it is crucial", "let's dive", "good luck", "i hope this helps"]
VAR = re.compile(r"\{\{([A-Z0-9_]+)\}\}")


def parse_frontmatter(text):
    if not text.startswith("---\n"):
        return None, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return None, text
    fm = {}
    for line in text[4:end].splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip()
    return fm, text[end + 5:]


def lint(path):
    """Return a list of problems for one template file (empty list = pass)."""
    text = Path(path).read_text(encoding="utf-8")
    problems = []
    fm, body = parse_frontmatter(text)
    if fm is None:
        return ["missing YAML frontmatter"]
    for k in REQUIRED_KEYS:
        if not fm.get(k):
            problems.append(f"frontmatter key '{k}' missing or empty")
    if fm.get("template") and fm["template"] != Path(path).stem:
        problems.append(f"template name '{fm['template']}' does not match file name '{Path(path).stem}'")
    if fm.get("version") and not re.fullmatch(r"\d+\.\d+\.\d+", fm["version"]):
        problems.append("version is not X.Y.Z")
    declared = set(re.findall(r"[A-Z0-9_]+", fm.get("variables", "")))
    used = set(VAR.findall(body)) - META_TOKENS
    for v in sorted(used - declared):
        problems.append(f"variable {{{{{v}}}}} used but not declared")
    for v in sorted(declared - used):
        problems.append(f"variable {v} declared but never used")
    headings = [h.strip() for h in re.findall(r"^## (.+)$", body, re.M)]
    if not headings or headings[0] != "How to use":
        problems.append("first section must be '## How to use'")
    if not headings or headings[-1] != "Before you hand back":
        problems.append("last section must be '## Before you hand back'")
    else:
        tail = body.split("## Before you hand back", 1)[1]
        items = re.findall(r"^- \[ \] .+$", tail, re.M)
        if not items:
            problems.append("checklist has no '- [ ]' items")
    for line in body.splitlines():
        low = line.lower()
        if low.lstrip().startswith(("bad:", "- bad", "| bad")):
            continue  # labeled bad examples may quote filler
        for f in FILLER:
            if f in low:
                problems.append(f"filler phrase '{f}' in: {line.strip()[:70]}")
    return problems


def main(argv):
    root = Path(__file__).resolve().parent.parent
    paths = argv or sorted(str(p) for p in (root / "templates").glob("*.md"))
    failed = 0
    for p in paths:
        probs = lint(p)
        print(f"{'PASS' if not probs else 'FAIL'}  {Path(p).name}")
        for pr in probs:
            print(f"      - {pr}")
        failed += bool(probs)
    print(f"\n{len(paths) - failed}/{len(paths)} templates pass")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
