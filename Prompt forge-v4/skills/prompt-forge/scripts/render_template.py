#!/usr/bin/env python3
"""Demo: fill a template's {{VARIABLES}} from a JSON file and strip the template-only sections.

Usage: python3 scripts/render_template.py templates/create-prompt.md examples/create-prompt.values.json [out.md]
Prints the rendered artifact (or writes it to out.md). Reports any variable left unfilled.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lint_templates import parse_frontmatter, META_TOKENS  # noqa: E402


def render(template_text, values):
    _, body = parse_frontmatter(template_text)
    # drop the template-only sections: "How to use" and "Before you hand back"
    body = re.sub(r"^## How to use\n.*?(?=^# |^## (?!How to use))", "", body, count=1, flags=re.S | re.M)
    body = body.split("## Before you hand back", 1)[0].rstrip() + "\n"
    out = re.sub(r"\{\{([A-Z0-9_]+)\}\}", lambda m: str(values.get(m.group(1), m.group(0))), body)
    missing = sorted(set(re.findall(r"\{\{([A-Z0-9_]+)\}\}", out)) - META_TOKENS)
    return out, missing


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    text = Path(argv[0]).read_text(encoding="utf-8")
    values = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    out, missing = render(text, values)
    if len(argv) > 2:
        Path(argv[2]).write_text(out, encoding="utf-8")
        print(f"wrote {argv[2]}")
    else:
        print(out)
    if missing:
        print(f"unfilled variables: {', '.join(missing)}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
