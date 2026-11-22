#!/usr/bin/env node
// Structural eval tier — free, runs in CI. Asserts the eval corpus and the
// public prose invariants hold. Exits 1 on any failure OR if zero assertions
// ran (a green run that asserts nothing is a fail).
import { readFileSync, existsSync, readdirSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
let assertions = 0;
let failures = 0;

function check(ok, label) {
  assertions++;
  if (ok) {
    console.log(`  ok  ${label}`);
  } else {
    failures++;
    console.error(`FAIL  ${label}`);
  }
}

function readJsonl(relPath) {
  const rows = [];
  const text = readFileSync(join(root, relPath), "utf8");
  text.split("\n").forEach((line, i) => {
    if (!line.trim()) return;
    try {
      rows.push(JSON.parse(line));
    } catch {
      check(false, `${relPath}:${i + 1} parses as JSON`);
    }
  });
  check(rows.length > 0, `${relPath} parses and is non-empty (${rows.length} rows)`);
  return rows;
}

const HEAVY = ["audit", "design"];

// --- 1. Routing corpus: parse, labels, volume, both classes, unique ids ---
console.log("\n[routing]");
for (const skill of HEAVY) {
  const rows = readJsonl(`evals/routing/${skill}.jsonl`);
  check(rows.length >= 20, `routing/${skill}: >=20 queries (${rows.length})`);
  check(
    rows.every((r) => r.label === "positive" || r.label === "negative"),
    `routing/${skill}: every query labeled positive|negative`
  );
  check(
    rows.every((r) => r.id && r.skill === skill && typeof r.query === "string" && r.query.length > 0),
    `routing/${skill}: every row has id, skill, non-empty query`
  );
  const pos = rows.filter((r) => r.label === "positive").length;
  const neg = rows.filter((r) => r.label === "negative").length;
  check(pos >= 5 && neg >= 5, `routing/${skill}: both classes represented (${pos}+ / ${neg}-)`);
  check(new Set(rows.map((r) => r.id)).size === rows.length, `routing/${skill}: ids unique`);
}

// --- 2. Guard corpus ---
console.log("\n[guard]");
{
  const rows = readJsonl("evals/guard/cases.jsonl");
  for (const skill of HEAVY) {
    const mine = rows.filter((r) => r.skill === skill);
    check(mine.length >= 2, `guard: >=2 cases for ${skill} (${mine.length})`);
  }
  check(
    rows.every((r) => r.expect === "no-autofire" && r.prompt),
    "guard: every case has a prompt and expect=no-autofire"
  );
}

// --- 3. Behavioral corpus ---
console.log("\n[behavioral]");
for (const skill of HEAVY) {
  const rows = readJsonl(`evals/behavioral/${skill}.jsonl`);
  check(rows.length >= 3, `behavioral/${skill}: >=3 cases (${rows.length})`);
  check(
    rows.every(
      (r) =>
        r.id &&
        typeof r.setup === "string" &&
        typeof r.invocation === "string" &&
        Array.isArray(r.expect) &&
        r.expect.length >= 2
    ),
    `behavioral/${skill}: every case has id, setup, invocation, >=2 expect lines`
  );
}

// --- 4. Pure-trigger lint on heavy-skill descriptions ---
// A description is a trigger, not a workflow summary: it says WHEN to reach
// for the skill, never enumerates the phases the body owns (agents that read
// a workflow summary execute the summary and skip the body).
console.log("\n[description lint]");
function frontmatterDescription(relPath) {
  const text = readFileSync(join(root, relPath), "utf8");
  const fm = text.match(/^---\n([\s\S]*?)\n---/);
  if (!fm) return null;
  const line = fm[1].split("\n").find((l) => l.startsWith("description:"));
  return line ? line.replace(/^description:\s*/, "").trim() : null;
}
const BANNED = [
  [/→/, "no arrows (workflow chaining)"],
  [/\bthen\b/i, "no 'then' (step sequencing)"],
  [/\bphase\b/i, "no 'phase'"],
  [/\bpipeline\b/i, "no 'pipeline'"],
  [/\bworkflow\b/i, "no 'workflow'"],
  [/\bstep\s*\d/i, "no numbered steps"],
  [/\b\d+\.\s/, "no numbered lists"],
];
for (const skill of HEAVY) {
  const desc = frontmatterDescription(`skills/${skill}/SKILL.md`);
  check(!!desc, `${skill}: description present in frontmatter`);
  if (!desc) continue;
  check(/^Use when /.test(desc), `${skill}: description starts with "Use when"`);
  for (const [re, label] of BANNED) {
    check(!re.test(desc), `${skill}: ${label}`);
  }
  const sentences = desc.split(/[.!?]+\s|[.!?]$/).filter((s) => s.trim()).length;
  check(sentences <= 3, `${skill}: <=3 sentences (${sentences})`);
  check(desc.length <= 350, `${skill}: <=350 chars (${desc.length})`);
}

// --- 5. llms.txt paths resolve ---
console.log("\n[llms.txt]");
{
  const p = join(root, "llms.txt");
  check(existsSync(p), "llms.txt exists at repo root");
  if (existsSync(p)) {
    const links = [...readFileSync(p, "utf8").matchAll(/\]\(([^)]+)\)/g)].map((m) => m[1]);
    check(links.length >= 5, `llms.txt: references >=5 paths (${links.length})`);
    for (const link of links) {
      if (/^https?:/.test(link)) continue;
      check(existsSync(join(root, link)), `llms.txt path resolves: ${link}`);
    }
  }
}

// --- Verdict ---
console.log(`\n${assertions} assertions, ${failures} failures`);
if (assertions === 0) {
  console.error("FAIL: zero assertions ran");
  process.exit(1);
}
process.exit(failures ? 1 : 0);
