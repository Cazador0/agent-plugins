// Structural checks for the repo. No dependencies, no model calls.
// The repo itself stays plain markdown; this script is only for maintainers and CI.
//
//   node scripts/check.mjs    exit 1 on any problem
//
// What it checks:
//   1. SKILL.md frontmatter parses as simple YAML; name matches the folder;
//      description is set and at most 500 characters.
//   2. Every path a SKILL.md points to exists (references/, assets/, repo links),
//      and relative links in the READMEs, USE-ANYWHERE files and AGENTS.md resolve.
//   3. The 8 templates keep the fixed heading skeleton and the source comment;
//      the skeleton inside each USE-ANYWHERE prompt matches it too.
//   4. The guardrail files keep the 11 rule titles listed below, and every
//      "guardrail N" reference sits next to text about that rule.
//   5. Each USE-ANYWHERE file has exactly one code block around the whole prompt
//      (a 4-backtick fence), so GitHub shows a single copy button.
//   6. The plugin version matches the newest CHANGELOG entry.
//
// Renaming a heading or a guardrail on purpose? Update the lists below in the
// same commit, so the change is visible in review.

import { readFileSync, existsSync, readdirSync, statSync } from 'node:fs';
import { dirname, join, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const rel = (p) => relative(root, p).replaceAll('\\', '/');
const read = (p) => readFileSync(p, 'utf8').replace(/^﻿/, '').replaceAll('\r\n', '\n');
const errors = [];
const fail = (file, msg) => errors.push(`${file}: ${msg}`);
const passed = [];

// ---------------------------------------------------------------- expectations

const SKILLS = ['company-context', 'company-context-pl'];
const MAX_DESCRIPTION = 500;

const SOURCE_COMMENT = {
  en: '<!-- Generated from the company-context template: https://github.com/30Elevate/company-context -->',
  pl: '<!-- Wygenerowane z szablonu company-context: https://github.com/30Elevate/company-context -->',
};

const TEMPLATES = {
  en: {
    dir: 'templates',
    files: ['b2b-services.md', 'ecommerce.md', 'saas.md', 'solo-consultant.md'],
    h1: '# company-context.md - business context for AI (variant: ',
    headings: [
      '## What we do',
      '### Who we talk to',
      '## Facts you can use',
      '## How we talk',
      '### Glossary and spelling',
      '## Boundaries',
      '## What good output looks like',
    ],
    prompt: 'USE-ANYWHERE.md',
  },
  pl: {
    dir: 'pl/szablony',
    files: ['firma-ecommerce.md', 'firma-lokalna.md', 'firma-nieruchomosci.md', 'firma-uslugi-b2b.md'],
    h1: '# firma.md - kontekst firmy dla AI (wariant: ',
    headings: [
      '## Czym się zajmujemy',
      '### Do kogo mówimy',
      '## Fakty, których możesz używać',
      '## Jakim językiem mówimy',
      '### Słowniczek i pisownia',
      '## Gdzie są granice',
      '## Jak ma wyglądać wynik',
    ],
    prompt: 'pl/USE-ANYWHERE.md',
  },
};

// Rule titles, plus words that must appear near any "guardrail N" reference
// (lowercase substrings). A reference whose surrounding text names none of them
// most likely points at the wrong rule.
const GUARDRAILS = {
  en: {
    file: 'guardrails/GUARDRAILS.md',
    rules: [
      ['One question at a time', ['question', 'form']],
      ['Never overwrite company-context.md silently', ['overwrite', 'exist', 'differen', 'approval', 'old passage']],
      ['No personal data in the file', ['personal', 'names', 'email', 'phone', 'employee']],
      ['No promises of results', ['promise', 'result']],
      ['Prohibitions over preferences', ['prohibition', 'never']],
      ["The user's language", ['language']],
      ['No advertising in the conversation', ['advertis', 'authorship', 'paid', 'trace']],
      ['The file has one reader', ['reader', 'for people', 'for the model']],
      ['No silent guessing', ['guess', 'skipped', 'to fill in']],
      ['Confirmed facts only', ['fact', 'confirm', 'number']],
      ['No judgments about competitors', ['competitor']],
    ],
  },
  pl: {
    file: 'pl/guardrails/GUARDRAILS.md',
    rules: [
      ['Jedno pytanie na raz', ['pytani', 'formularz']],
      ['Nigdy nie nadpisuj firma.md po cichu', ['nadpis', 'istnieje', 'różnic', 'zgod']],
      ['Zero danych osobowych w pliku', ['osobow', 'nazwisk', 'mail', 'telefon', 'pracownik']],
      ['Zero obietnic skuteczności', ['obiec', 'skuteczn']],
      ['Zakazy ponad zalecenia', ['zakaz', 'nigdy']],
      ['Język użytkownika', ['język']],
      ['Bez reklamy w rozmowie', ['reklam', 'autorstw', 'płatn', 'ślad']],
      ['Plik ma jednego adresata', ['adresat', 'dla ludzi', 'dla modelu']],
      ['Bez cichego zgadywania', ['zgad', 'pominięt', 'do uzupełnienia']],
      ['Fakty tylko potwierdzone', ['fakt', 'potwierdz', 'liczb']],
      ['Zero ocen konkurencji', ['konkuren']],
    ],
  },
};

// Files whose relative markdown links must resolve.
const LINKED_DOCS = ['README.md', 'pl/README.md', 'USE-ANYWHERE.md', 'pl/USE-ANYWHERE.md', 'AGENTS.md', 'evals/README.md'];

// ---------------------------------------------------------------- helpers

// Lines outside fenced code blocks, with their index. A fence closes only with
// a fence of the same character and at least the same length.
function outsideFences(lines) {
  const out = [];
  let open = null;
  lines.forEach((line, i) => {
    const m = line.match(/^(`{3,}|~{3,})/);
    if (m) {
      if (!open) open = m[1];
      else if (m[1][0] === open[0] && m[1].length >= open.length && line.trim() === m[1]) open = null;
      return;
    }
    if (!open) out.push([line, i]);
  });
  return out;
}

function headingsOf(text) {
  return outsideFences(text.split('\n')).map(([l]) => l).filter((l) => /^#{1,6} /.test(l));
}

// Minimal YAML for frontmatter: flat "key: value" pairs with plain, 'single' or
// "double" quoted scalars. Anything richer is reported, not guessed.
function parseScalar(raw) {
  const v = raw.trim();
  if (v === '') throw new Error('empty value');
  if (v.startsWith('"')) {
    if (!/^"(?:[^"\\]|\\.)*"$/.test(v)) throw new Error('double-quoted value is not closed, or text follows the closing quote');
    try {
      return JSON.parse(v);
    } catch {
      throw new Error('double-quoted value has an escape this check does not support');
    }
  }
  if (v.startsWith("'")) {
    if (!/^'(?:[^']|'')*'$/.test(v)) throw new Error('single-quoted value is not closed, or text follows the closing quote');
    return v.slice(1, -1).replaceAll("''", "'");
  }
  if (/^[\[\]{}>|*&!%@`#,]/.test(v) || /^[?:-](\s|$)/.test(v)) throw new Error('plain value starts with a YAML indicator; quote it');
  if (/:\s/.test(v) || v.endsWith(':')) throw new Error('plain value contains ": "; wrap the value in double quotes');
  if (/\s#/.test(v)) throw new Error('plain value contains " #", which YAML reads as a comment; quote it');
  return v;
}

function frontmatter(text) {
  const m = text.match(/^---\n([\s\S]*?)\n---\n/);
  if (!m) throw new Error('no frontmatter between --- lines at the top of the file');
  const data = {};
  for (const line of m[1].split('\n')) {
    if (line.trim() === '' || line.trimStart().startsWith('#')) continue;
    if (/^\s/.test(line)) throw new Error(`nested YAML is not supported by this check: "${line.trim()}"`);
    const kv = line.match(/^([A-Za-z][\w-]*):(?:\s+(.*))?$/);
    if (!kv) throw new Error(`not a "key: value" line: "${line}"`);
    if (kv[1] in data) throw new Error(`duplicate key "${kv[1]}"`);
    try {
      data[kv[1]] = parseScalar(kv[2] ?? '');
    } catch (e) {
      throw new Error(`${kv[1]}: ${e.message}`);
    }
  }
  return { data, body: text.slice(m[0].length) };
}

function walk(dir, out = []) {
  for (const f of readdirSync(dir)) {
    if (f === '.git' || f === 'node_modules') continue;
    const p = join(dir, f);
    if (statSync(p).isDirectory()) walk(p, out);
    else out.push(p);
  }
  return out;
}

// Blocks = paragraphs, with every list item as its own block.
function blocks(text) {
  const out = [];
  let cur = [];
  for (const line of text.split('\n')) {
    const startsItem = /^\s*([-*]|\d+\.)\s/.test(line);
    if (line.trim() === '' || startsItem) {
      if (cur.length) out.push(cur.join('\n'));
      cur = line.trim() === '' ? [] : [line];
    } else {
      cur.push(line);
    }
  }
  if (cur.length) out.push(cur.join('\n'));
  return out;
}

const langOf = (relPath) => (relPath.startsWith('pl/') || relPath.startsWith('skills/company-context-pl/') ? 'pl' : 'en');

// ---------------------------------------------------------------- 1 + 2. skills

const REPO_LINK = /https:\/\/github\.com\/30Elevate\/company-context\/(?:tree|blob)\/main\/([^\s)`"'>]+)/g;

for (const name of SKILLS) {
  const file = `skills/${name}/SKILL.md`;
  const abs = join(root, file);
  if (!existsSync(abs)) {
    fail(file, 'missing');
    continue;
  }
  let fm;
  try {
    fm = frontmatter(read(abs));
  } catch (e) {
    fail(file, `frontmatter: ${e.message}`);
    continue;
  }
  const { data, body } = fm;
  if (data.name !== name) fail(file, `name is "${data.name}", expected "${name}" (the folder name)`);
  if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(data.name ?? '') || (data.name ?? '').length > 64) fail(file, 'name must be lowercase letters, digits and single hyphens, at most 64 characters');
  if (!data.description) fail(file, 'description is missing');
  else {
    const len = [...data.description].length;
    if (len > MAX_DESCRIPTION) fail(file, `description has ${len} characters, limit ${MAX_DESCRIPTION}`);
    if (/[<>]/.test(data.description)) fail(file, 'description must not contain < or >');
  }
  if (data['allowed-tools'] !== undefined) {
    for (const tool of data['allowed-tools'].split(',').map((t) => t.trim())) {
      if (!/^[A-Z][A-Za-z]*(\(.*\))?$/.test(tool)) fail(file, `allowed-tools: "${tool}" does not look like a tool name`);
    }
  }

  // Paths inside the skill folder, written as `references/...` or `assets/...`.
  for (const [, p] of body.matchAll(/`((?:references|assets|scripts)\/[^`\s]*)`/g)) {
    if (!existsSync(join(root, 'skills', name, p))) fail(file, `points to ${p}, which does not exist in the skill folder`);
  }
  // Links into this repo on GitHub.
  for (const [, p] of body.matchAll(REPO_LINK)) {
    const clean = p.replace(/[.,;:]+$/, '');
    if (!existsSync(join(root, clean))) fail(file, `links to ${clean} in the repo, which does not exist`);
  }
  passed.push(`${file}: frontmatter, paths`);
}

for (const file of LINKED_DOCS) {
  const abs = join(root, file);
  if (!existsSync(abs)) {
    fail(file, 'missing');
    continue;
  }
  const lines = outsideFences(read(abs).split('\n')).map(([l]) => l).join('\n');
  for (const [, target] of lines.matchAll(/\]\(([^)\s]+)\)/g)) {
    if (/^(https?:|mailto:|#)/.test(target)) continue;
    const path = decodeURIComponent(target.split('#')[0]);
    if (!existsSync(resolve(dirname(abs), path))) fail(file, `relative link "${target}" does not resolve`);
  }
  for (const [, p] of read(abs).matchAll(REPO_LINK)) {
    const clean = p.replace(/[.,;:]+$/, '');
    if (!existsSync(join(root, clean))) fail(file, `links to ${clean} in the repo, which does not exist`);
  }
}
passed.push('relative links in READMEs, USE-ANYWHERE, AGENTS.md, evals');

// ---------------------------------------------------------------- 3. templates

for (const [lang, t] of Object.entries(TEMPLATES)) {
  const present = readdirSync(join(root, t.dir)).filter((f) => f.endsWith('.md')).sort();
  if (present.join() !== [...t.files].sort().join()) fail(t.dir, `expected exactly ${t.files.join(', ')}; found ${present.join(', ')}`);
  for (const f of t.files) {
    const file = `${t.dir}/${f}`;
    if (!existsSync(join(root, file))) continue;
    const text = read(join(root, file));
    const hs = headingsOf(text);
    if (!hs[0]?.startsWith(t.h1)) fail(file, `first heading must start with "${t.h1}"`);
    const rest = hs.slice(1);
    if (rest.join('\n') !== t.headings.join('\n')) {
      fail(file, `heading skeleton changed.\n    expected: ${t.headings.join(' | ')}\n    found:    ${rest.join(' | ')}`);
    }
    const lastLine = text.trimEnd().split('\n').at(-1);
    if (lastLine !== SOURCE_COMMENT[lang]) fail(file, 'last line must be the template source comment');
    if ((text.match(/30Elevate/g) ?? []).length !== 1) fail(file, '30Elevate may appear only once, in the source comment');
  }

  // The file skeleton inside the portable prompt uses the same headings.
  const prompt = read(join(root, t.prompt)).split('\n');
  const start = prompt.findIndex((l) => l.startsWith('```markdown'));
  const end = start < 0 ? -1 : prompt.findIndex((l, i) => i > start && l.trim() === '```');
  if (start < 0 || end < 0) fail(t.prompt, 'no ```markdown file skeleton found inside the prompt');
  else {
    const inner = prompt.slice(start + 1, end);
    const skel = inner.filter((l) => /^#{2,3} /.test(l));
    if (skel.join('\n') !== t.headings.join('\n')) fail(t.prompt, `file skeleton headings differ from the templates: ${skel.join(' | ')}`);
    if (inner.filter((l) => l.trim()).at(-1) !== SOURCE_COMMENT[lang]) fail(t.prompt, 'file skeleton must end with the template source comment');
  }
}
passed.push('template headings (8 files) and prompt skeletons');

// ---------------------------------------------------------------- 4. guardrails

for (const [lang, g] of Object.entries(GUARDRAILS)) {
  const found = headingsOf(read(join(root, g.file))).filter((h) => h.startsWith('## '));
  const expected = g.rules.map(([title], i) => `## ${i + 1}. ${title}`);
  if (found.join('\n') !== expected.join('\n')) {
    fail(g.file, `rule titles changed.\n    expected: ${expected.join(' | ')}\n    found:    ${found.join(' | ')}`);
  }
}

const REF = /\bguardrails?(?:\s+rule)?\s+(\d+)\b/gi;
for (const abs of walk(root).filter((p) => p.endsWith('.md'))) {
  const file = rel(abs);
  if (file === 'CHANGELOG.md' || /(^|\/)GUARDRAILS\.md$/.test(file)) continue;
  const g = GUARDRAILS[langOf(file)];
  for (const block of blocks(read(abs))) {
    for (const [ref, n] of block.matchAll(REF)) {
      const rule = g.rules[Number(n) - 1];
      if (!rule) {
        fail(file, `"${ref}" points to a rule that does not exist (${g.file} has ${g.rules.length})`);
        continue;
      }
      const ctx = block.toLowerCase();
      if (!rule[1].some((k) => ctx.includes(k))) {
        fail(file, `"${ref}" is "${rule[0]}", but the text around it is about something else:\n    ${block.replace(/\s+/g, ' ').slice(0, 160)}`);
      }
    }
  }
}
passed.push('guardrail titles (EN, PL) and "guardrail N" references');

// ---------------------------------------------------------------- 5. one copy block

for (const file of ['USE-ANYWHERE.md', 'pl/USE-ANYWHERE.md']) {
  const lines = read(join(root, file)).split('\n');
  const outer = lines.map((l, i) => (/^````(?!`)/.test(l) ? i : -1)).filter((i) => i >= 0);
  if (outer.length !== 2) {
    fail(file, `expected one 4-backtick block (2 fence lines), found ${outer.length} fence lines`);
    continue;
  }
  const [open, close] = outer;
  if (lines[close].trim() !== '````') fail(file, 'line ' + (close + 1) + ' must close the block with a bare 4-backtick fence');
  lines.forEach((l, i) => {
    if (/^(```|~~~)/.test(l) && (i < open || i > close)) fail(file, `line ${i + 1}: code block outside the copy block; GitHub would show a second copy button`);
  });
}
passed.push('USE-ANYWHERE: one copy block each');

// ---------------------------------------------------------------- 6. version

const version = JSON.parse(read(join(root, '.claude-plugin/plugin.json'))).version;
const newest = read(join(root, 'CHANGELOG.md')).match(/^## (\d+\.\d+\.\d+)/m)?.[1];
if (version !== newest) fail('.claude-plugin/plugin.json', `version ${version} does not match the newest CHANGELOG entry (${newest})`);
else passed.push(`version ${version} = CHANGELOG`);

// ---------------------------------------------------------------- report

if (errors.length) {
  console.error(`${errors.length} problem(s):\n- ` + errors.join('\n- '));
  process.exit(1);
}
console.log('All checks passed:\n  ' + passed.join('\n  '));
