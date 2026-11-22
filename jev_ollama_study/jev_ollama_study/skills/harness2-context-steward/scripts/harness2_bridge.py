#!/usr/bin/env python3
"""Export a candidate Harness² skill tree through its real, validated editable surface."""
from __future__ import annotations

import argparse
import base64
import importlib
import json
import re
import sys
from pathlib import Path

from context_common import NAME, digest, finish, load_manifest, read_json, stable_bytes, write_json
from memory_cycle import active


def api(root, substrate):
    root = Path(root).resolve(strict=True)
    if not (root / "harness2/core/tree.py").is_file():
        raise ValueError("Select an inspected Harness² checkout")
    sys.path.insert(0, str(root))
    tree = importlib.import_module("harness2.core.tree")
    context = importlib.import_module("harness2.core.context")
    module = importlib.import_module("harness2.substrate.codex" if substrate == "cx" else "harness2.substrate.opencode")
    surface = module.CODEX_SURFACE if substrate == "cx" else module.OPENCODE_SURFACE
    return tree, context, surface


def export(root, substrate, out, base_tree=None, memory_store=None, manifest=None, domain=None, mode=None):
    ht, hc, surface = api(root, substrate)
    out = Path(out).resolve()
    if out.exists():
        raise ValueError("Use a new export directory; existing harnesses are never overwritten")
    rejected = []
    tree = ht.read_tree(surface, base_tree, rejected=rejected) if base_tree else {}
    if rejected:
        raise ValueError(f"Base tree has unsupported files; resolve explicitly: {rejected}")
    package = Path(__file__).resolve().parent.parent
    prefix = f"{surface.skill_dir}/{NAME}"
    if any(p == prefix or p.startswith(prefix + "/") for p in tree):
        raise ValueError("Base already contains this skill; choose a clean baseline or explicitly review an update")
    packed = {}
    packed_file = package / "scripts/resources.json"
    if packed_file.is_file():
        packed = read_json(packed_file)
        # Revalidate decoded text; encoding must not bypass the upstream leak guard.
        for rel, value in packed.items():
            if value["encoding"] == "utf-8":
                hc.assert_tree_has_no_grader_verdicts({rel: value["text"]})
    else:
        for folder in ("references", "templates"):
            for path in sorted((package / folder).rglob("*")):
                if not path.is_file() or path.is_symlink():
                    continue
                rel = path.relative_to(package).as_posix()
                b = stable_bytes(path)
                try:
                    text = b.decode("utf-8")
                    hc.assert_tree_has_no_grader_verdicts({rel: text})
                    packed[rel] = {"encoding": "utf-8", "sha256": digest(b), "text": text}
                except UnicodeDecodeError:
                    packed[rel] = {"encoding": "base64", "sha256": digest(b), "data": base64.b64encode(b).decode()}
    core = (package / "SKILL.md").read_text(encoding="utf-8")
    core = re.sub(r"\[([^\]]+)\]\(((?:references|templates)/[^)]+)\)", lambda m: f"`{m[2]}` ({m[1]})", core)
    core += ("\n\n## Harness² export resource access\n\n"
             "This exported tree stores references and templates by their original keys in "
             "`scripts/resources.json`. Read a text resource with:\n\n"
             f"```bash\npython3 {prefix}/scripts/contextctl.py resource references/protocol.md\n```\n\n"
             "Native Zed remains a separate host. Do not claim that this export adds a Zed substrate.\n")
    tree[prefix + "/SKILL.md"] = core
    for path in sorted((package / "scripts").glob("*.py")):
        if path.name.startswith("test_"):
            continue
        tree[prefix + "/scripts/" + path.name] = path.read_text(encoding="utf-8")
    tree[prefix + "/scripts/resources.json"] = json.dumps(packed, ensure_ascii=False, indent=2) + "\n"
    for path in surface.always_on:
        tree.setdefault(path, "")
    tree[surface.autotrigger_file] = tree[surface.autotrigger_file].rstrip() + (
        f"\nWhen a coding session needs specification context, Markdown review, drift clarification, "
        f"or evidence-backed harness learning, read {prefix}/SKILL.md and follow {NAME}. "
        "Keep replies concise; preserve requirements, decisions, uncertainties and source references in durable artifacts.\n"
    )
    lessons = {}
    if memory_store:
        if not all((manifest, domain, mode)):
            raise ValueError("Memory export needs manifest, domain and mode")
        m = load_manifest(manifest)
        lessons = active(memory_store, {"repo_id": m["repo_id"], "domain": domain, "mode": mode})
        target = "AGENTS.md" if substrate == "cx" else "LongTermMEMORY.md"
        for cid, c in sorted(lessons.items()):
            tree[target] = tree[target].rstrip() + f"\n\nScoped lesson {cid}\nCue: {c['cue']}\nAction: {c['lesson']}\n"
    for rel in tree:
        if not ht.is_allowed(surface, rel):
            raise ValueError(f"Export is outside the editable surface: {rel}")
    ht.autotrigger(surface, tree)
    census = ht.validate(surface, tree, allow_subagents=False)
    hc.assert_tree_has_no_grader_verdicts(tree)
    ht.write_tree(surface, tree, out, stubs=False)
    rejected_after = []
    roundtrip = ht.read_tree(surface, out, rejected=rejected_after)
    if rejected_after or roundtrip != tree:
        raise ValueError("Export did not round-trip through Harness²")
    return {"substrate": substrate, "out": str(out), "census": census,
            "resource_count": len(packed), "accepted_lessons": sorted(lessons),
            "tree_hash": digest(json.dumps(tree, sort_keys=True)),
            "status": "validated_candidate",
            "next": "Use as an adapter's base/candidate harness; adoption and native Library.add remain owned by Harness²."}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--harness2-root", required=True)
    p.add_argument("--substrate", choices=["cx", "oc"], required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--base-tree")
    p.add_argument("--memory-store")
    p.add_argument("--manifest")
    p.add_argument("--domain")
    p.add_argument("--mode", choices=["agg", "seq"])
    p.add_argument("--report")
    args = p.parse_args()
    r = export(args.harness2_root, args.substrate, args.out, args.base_tree,
               args.memory_store, args.manifest, args.domain, args.mode)
    if args.report:
        if Path(args.report).resolve().is_relative_to(Path(args.out).resolve()):
            raise ValueError("Keep the report outside the editable harness tree")
        write_json(args.report, r)
    print(json.dumps(r, indent=2))


if __name__ == "__main__":
    finish(main)
