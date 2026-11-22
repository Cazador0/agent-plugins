"""Portable contracts and validation. No model output is an authorization."""

from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path
from typing import Any

RESOURCES = Path(__file__).with_name("resources")
SC_IDS = [f"SC-{n:03}" for n in range(1, 5)]
ID = r"^[A-Z][A-Z0-9_-]{0,63}$"
HEX = r"^[0-9a-f]{64}$"
TECHNOLOGY_TERMS = [
    "Ollama", "Jev", "Qwen", "Bonsai", "Python", "JavaScript", "TypeScript",
    "React", "Docker", "Kubernetes", "LangGraph", "LangChain", "Metal", "MLX",
    "SQLite", "PostgreSQL", "Redis", "MCP", "API", "HTTP", "JSON", "Git",
    "GitHub", "Gitea", "Zed", "OpenHands", "Deep Agents", "CUDA", "llama.cpp",
]


class ContractError(ValueError):
    pass


def canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")


def digest(value: Any) -> str:
    return hashlib.sha256(canonical(value)).hexdigest()


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_json(path: Path, maximum: int = 262144) -> Any:
    data = path.read_bytes()
    if len(data) > maximum:
        raise ContractError(f"File exceeds {maximum} bytes: {path.name}")
    return loads_json(data)


def loads_json(data: bytes | str) -> Any:

    def unique_pairs(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ContractError(f"Duplicate JSON key: {key}")
            result[key] = value
        return result

    return json.loads(data, object_pairs_hook=unique_pairs,
                      parse_constant=lambda value: (_ for _ in ()).throw(
                          ContractError(f"Non-finite JSON number: {value}")))


def resource(name: str) -> Any:
    return load_json(RESOURCES / name)


def template_hash() -> str:
    return file_hash(RESOURCES / "story-template.json")


def object_schema(properties, required=None):
    return {"type": "object", "properties": properties,
            "required": list(properties) if required is None else required,
            "additionalProperties": False}


TEXT = {"type": "string", "minLength": 1, "maxLength": 4000}
IDENT = {"type": "string", "pattern": ID}
HASH = {"type": "string", "pattern": HEX}


def array_schema(item, minimum=1, maximum=100):
    return {"type": "array", "items": item, "minItems": minimum, "maxItems": maximum}


SCHEMA = object_schema({
    "schema_version": {"const": 1}, "id": IDENT, "title": TEXT,
    "template_sha256": HASH, "problem_statement": TEXT,
    "goals": array_schema(TEXT), "objectives": array_schema(TEXT),
    "question_answers": object_schema({
        key: object_schema({"answer": TEXT, "evidence_reference": TEXT})
        for key in ("Q4", "Q16")
    }),
    "success_criteria": array_schema(object_schema({
        "id": {"enum": SC_IDS}, "outcome": TEXT,
        "metric": object_schema({
            "name": TEXT, "population": TEXT,
            "comparator": {"enum": [">=", "<=", "=", ">", "<"]},
            "target": {"type": "number"}, "unit": TEXT,
            "baseline": {"type": ["number", "null"]},
        }),
        "timeframe": object_schema({
            "amount": {"type": "number", "exclusiveMinimum": 0},
            "unit": {"enum": ["seconds", "minutes", "hours", "days", "weeks", "months"]},
            "anchor": TEXT,
        }),
        "measurement": TEXT,
        "source_questions": array_schema({"enum": ["Q4", "Q16"]}, 1, 2),
    }), 4, 4),
    "plan": array_schema(TEXT),
    "tasks": array_schema(object_schema({
        "id": IDENT, "description": TEXT,
        "phase": {"enum": ["plan", "implement", "verify", "handoff"]},
        "criterion_ids": array_schema({"enum": SC_IDS}),
        "scenario_ids": array_schema(IDENT),
        "depends_on": array_schema(IDENT, 0),
    })),
    "breakdown": object_schema({
        "inventory": array_schema(object_schema({
            "key": TEXT, "name": TEXT, "path": TEXT, "sha256": HASH,
        }), 0),
        "assessments": array_schema(object_schema({
            "key": TEXT, "applicable": {"type": "boolean"}, "reason": TEXT,
            "evidence_path": {"type": ["string", "null"]},
            "evidence_sha256": {"type": ["string", "null"]},
        }), 0),
        "fallback_reason": {"type": "string", "maxLength": 4000},
    }),
    "acceptance_scenarios": array_schema(object_schema({
        "id": IDENT, "criterion_ids": array_schema({"enum": SC_IDS}),
        "given": TEXT, "when": TEXT, "then": TEXT, "verification": TEXT,
    })),
})
SCHEMA["$schema"] = "https://json-schema.org/draft/2020-12/schema"
SCHEMA["title"] = "Coding story with four success criteria"


def schema_errors(value: Any, schema: dict, path: str = "$") -> list[str]:
    """Validate the explicit subset used by bundled schemas; not a general schema engine."""
    errors = []
    if "const" in schema and (value != schema["const"] or type(value) is bool):
        errors.append(f"{path}: expected constant {schema['const']}")
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: value outside allowed choices")
    expected = schema.get("type")
    types = expected if isinstance(expected, list) else [expected] if expected else []
    matches = {"object": isinstance(value, dict), "array": isinstance(value, list),
               "string": isinstance(value, str), "number": type(value) in (int, float),
               "integer": type(value) is int, "boolean": type(value) is bool,
               "null": value is None}
    if types and not any(matches.get(t, False) for t in types):
        return errors + [f"{path}: expected {'/'.join(types)}"]
    if isinstance(value, dict):
        for key in schema.get("required", []):
            if key not in value:
                errors.append(f"{path}.{key}: required")
        properties = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            errors += [f"{path}.{key}: unknown field" for key in value if key not in properties]
        for key, child in properties.items():
            if key in value:
                errors += schema_errors(value[key], child, f"{path}.{key}")
    elif isinstance(value, list):
        if len(value) < schema.get("minItems", 0) or len(value) > schema.get("maxItems", math.inf):
            errors.append(f"{path}: invalid number of entries")
        for i, item in enumerate(value):
            errors += schema_errors(item, schema.get("items", {}), f"{path}[{i}]")
    elif isinstance(value, str):
        if len(value.strip()) < schema.get("minLength", 0) or len(value) > schema.get("maxLength", math.inf):
            errors.append(f"{path}: invalid text length")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errors.append(f"{path}: invalid format")
    elif type(value) in (int, float):
        if not math.isfinite(value):
            errors.append(f"{path}: finite number required")
        if value <= schema.get("exclusiveMinimum", -math.inf):
            errors.append(f"{path}: number too small")
    return errors


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for child in value.values():
            yield from strings(child)
    elif isinstance(value, list):
        for child in value:
            yield from strings(child)


def validate_story(story: Any, extra_terms: list[str] | None = None) -> list[str]:
    errors = schema_errors(story, SCHEMA)
    if errors:
        return errors
    if story["template_sha256"] != template_hash():
        errors.append("template_sha256: story does not use the installed canonical template")
    if sorted(sc["id"] for sc in story["success_criteria"]) != SC_IDS:
        errors.append("success_criteria: exactly SC-001 through SC-004 are required")
    questions = set()
    for sc in story["success_criteria"]:
        questions.update(sc["source_questions"])
        text = " ".join(strings(sc))
        for term in TECHNOLOGY_TERMS + (extra_terms or []):
            if re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", text, re.IGNORECASE):
                errors.append(f"{sc['id']}: named technology '{term}' is forbidden in success criteria")
        if sc["metric"]["unit"].casefold() in ("percent", "%") and not 0 <= sc["metric"]["target"] <= 100:
            errors.append(f"{sc['id']}: percentage must be between 0 and 100")
    if questions != {"Q4", "Q16"}:
        errors.append("success_criteria: collectively trace outcomes to both Q4 and Q16")
    for text in strings(story):
        if re.search(r"\{\{|\bTODO\b|\bTBD\b|\[NEEDS CLARIFICATION", text, re.I):
            errors.append("story contains unresolved placeholder text")
            break
    tasks = story["tasks"]
    scenarios = story["acceptance_scenarios"]
    for label, rows in (("tasks", tasks), ("acceptance_scenarios", scenarios)):
        if len({x["id"] for x in rows}) != len(rows):
            errors.append(f"{label}: duplicate IDs")
        coverage = {ref for x in rows for ref in x["criterion_ids"]}
        if coverage != set(SC_IDS):
            errors.append(f"{label}: all four criteria require traceability")
    task_ids = {x["id"] for x in tasks}
    scenario_ids = {x["id"] for x in scenarios}
    if {ref for task in tasks for ref in task["scenario_ids"]} != scenario_ids:
        errors.append("tasks: every acceptance scenario must map to a task; unknown scenarios are forbidden")
    if not {"implement", "verify", "handoff"}.issubset({task["phase"] for task in tasks}):
        errors.append("tasks: implement, verify and handoff phases are all required")
    graph = {task["id"]: task["depends_on"] for task in tasks}
    active, visited = set(), set()

    def visit(task_id):
        if task_id in active:
            raise ContractError("tasks: dependency cycle")
        if task_id in visited:
            return
        if task_id not in graph:
            raise ContractError("tasks: unknown dependency")
        active.add(task_id)
        for dependency in graph[task_id]:
            visit(dependency)
        active.remove(task_id)
        visited.add(task_id)

    try:
        for task_id in task_ids:
            visit(task_id)
    except ContractError as exc:
        errors.append(str(exc))
    inventory = story["breakdown"]["inventory"]
    assessments = story["breakdown"]["assessments"]
    if (len({x["key"] for x in inventory}) != len(inventory)
            or len({x["key"] for x in assessments}) != len(assessments)
            or {x["key"] for x in inventory} != {x["key"] for x in assessments}):
        errors.append("breakdown: every discovered skill needs exactly one applicability assessment")
    if not inventory and not story["breakdown"]["fallback_reason"].strip():
        errors.append("breakdown: record an explicit fallback when no skills are installed")
    for assessment in assessments:
        if assessment["applicable"] and not (assessment["evidence_path"] and
                                               re.fullmatch(HEX, assessment["evidence_sha256"] or "")):
            errors.append(f"breakdown: applicable skill {assessment['key']} needs usage evidence and its hash")
    return errors


def new_story(story_id: str, title: str) -> dict:
    if not re.fullmatch(ID, story_id):
        raise ContractError("Invalid story ID")
    story = resource("story-template.json")
    story.update(id=story_id, title=title, template_sha256=template_hash())
    return story


def render_story(story: dict) -> str:
    """One source of truth: the Markdown view is generated from the contract."""
    sc_template = (RESOURCES / "success-criteria.md").read_text()
    lines = [f"# {story['id']}: {story['title']}", "", "## Problem statement", "",
             story["problem_statement"], "", "## Goals and objectives", ""]
    lines += [f"- Goal: {x}" for x in story["goals"]]
    lines += [f"- Objective: {x}" for x in story["objectives"]]
    lines += ["", "## Success criteria", "", "Confirmation is recorded by the operator in the controller; this file cannot approve itself.", ""]
    for sc in story["success_criteria"]:
        m, t = sc["metric"], sc["timeframe"]
        values = {"id": sc["id"], "outcome": sc["outcome"], "target": str(m["target"]),
                  "comparator": m["comparator"], "unit": m["unit"], "metric": m["name"],
                  "population": m["population"], "amount": str(t["amount"]),
                  "time_unit": t["unit"], "anchor": t["anchor"],
                  "measurement": sc["measurement"], "sources": ", ".join(sc["source_questions"])}
        lines += [sc_template.format_map(values), ""]
    lines += ["## Plan", ""] + [f"{n}. {step}" for n, step in enumerate(story["plan"], 1)]
    lines += ["", "## Tasks", ""] + [f"- {task['id']} ({task['phase']}): {task['description']}" for task in story["tasks"]]
    lines += ["", "## Acceptance scenarios", ""]
    for scenario in story["acceptance_scenarios"]:
        lines += [f"### {scenario['id']}", "", f"Given {scenario['given']}, when {scenario['when']}, then {scenario['then']}.",
                  f"Verification: {scenario['verification']}", ""]
    return "\n".join(lines) + "\n"
