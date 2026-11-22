#!/usr/bin/env node
/**
 * Skill-loadability check: every SKILL.md must actually parse.
 *
 * Why this exists: three skills once shipped with an unquoted `description:`
 * containing ": " (colon-space). YAML reads that as a nested mapping, the
 * frontmatter fails to parse, and the loader silently drops EVERY field -
 * name and description included. The skill installs fine, shows up on disk,
 * and can never be matched to a user request. Nothing else in CI caught it,
 * because the endpoint checks only test the live API, not the packaging.
 *
 * A skill nobody can trigger is worse than a missing skill: it looks shipped.
 */

import fs from 'node:fs';
import path from 'node:path';
import { parse as parseYaml } from 'yaml';

const SKILLS_DIR = 'skills';
const MAX_DESC = 1024; // combined description budget; keep well under the 1536 hard cap

let failed = 0;
const fail = (msg) => { console.log(`FAIL  ${msg}`); failed++; };
const pass = (msg) => console.log(`PASS  ${msg}`);

const dirs = fs.readdirSync(SKILLS_DIR).filter((d) => fs.statSync(path.join(SKILLS_DIR, d)).isDirectory());
if (!dirs.length) fail('no skill directories found');

for (const dir of dirs) {
  const file = path.join(SKILLS_DIR, dir, 'SKILL.md');
  if (!fs.existsSync(file)) { fail(`${dir}: no SKILL.md`); continue; }

  const text = fs.readFileSync(file, 'utf8');
  const m = text.match(/^---\n([\s\S]*?)\n---/);
  if (!m) { fail(`${dir}: no YAML frontmatter block`); continue; }

  let fm;
  try {
    fm = parseYaml(m[1]);
  } catch (e) {
    // The exact failure mode that shipped: quote the value and it parses.
    fail(`${dir}: frontmatter does not parse, so it loads with NO name and NO description and can never trigger -> ${e.message.split('\n')[0]}`);
    continue;
  }

  if (!fm || typeof fm !== 'object') { fail(`${dir}: frontmatter is not a mapping`); continue; }
  if (fm.name !== dir) { fail(`${dir}: name is ${JSON.stringify(fm.name)}, must equal the directory name`); continue; }
  if (!fm.description || typeof fm.description !== 'string') { fail(`${dir}: description missing or not a string`); continue; }
  if (fm.description.length > MAX_DESC) { fail(`${dir}: description ${fm.description.length} chars, over the ${MAX_DESC} budget`); continue; }

  pass(`${dir}  (name ok, description ${fm.description.length} chars)`);
}

// The manifests are what the marketplace reads; a syntax error there hides every skill.
const parsed = {};
for (const manifest of ['.claude-plugin/plugin.json', '.claude-plugin/marketplace.json', '.mcp.json']) {
  try {
    parsed[manifest] = JSON.parse(fs.readFileSync(manifest, 'utf8'));
    pass(`${manifest} parses`);
  } catch (e) {
    fail(`${manifest}: ${e.message}`);
  }
}

// plugin.json is the manifest Claude Code actually installs from (NOT
// marketplace.json). Without a `name` the plugin has no id to install under.
const plugin = parsed['.claude-plugin/plugin.json'];
if (plugin) {
  if (!plugin.name || typeof plugin.name !== 'string') fail('.claude-plugin/plugin.json: missing a string `name`, which is the plugin id');
  else if (!plugin.version) fail('.claude-plugin/plugin.json: missing `version`; the install cache is keyed on it, so edits ship to nobody');
  else pass(`.claude-plugin/plugin.json declares ${plugin.name}@${plugin.version}`);
}

// One version, everywhere. plugin.json's is what the install cache is keyed on,
// but a stale package.json or package-lock.json is how a release gets tagged and
// published as a version nobody agreed on. package-lock drifts silently, because
// bumping package.json by hand does not touch it and `npm install` only rewrites
// it later, on someone else's machine.
if (plugin && plugin.version) {
  for (const file of ['package.json', 'package-lock.json']) {
    let v;
    try {
      const j = JSON.parse(fs.readFileSync(file, 'utf8'));
      v = file === 'package-lock.json' ? [j.version, j.packages?.['']?.version] : [j.version];
    } catch (e) { fail(`${file}: ${e.message}`); continue; }
    const bad = v.filter((x) => x !== plugin.version);
    if (bad.length) fail(`${file}: version ${bad.map((x) => JSON.stringify(x)).join(' / ')}, but plugin.json says ${plugin.version}. Run \`npm version\` or \`npm install --package-lock-only\` so all three agree.`);
    else pass(`${file} version matches plugin.json (${plugin.version})`);
  }
}

// THE MCP TRAP, verified on Claude Code 2.1.220 (see README "Maintainer note"):
// `mcpServers` declared INLINE in plugin.json does not load ("MCP servers (0)").
// Only a .mcp.json at the plugin ROOT does. Folding one into the other looks
// like removing redundant config and silently unwires the server.
if (plugin && plugin.mcpServers) {
  fail('.claude-plugin/plugin.json declares `mcpServers` inline, which does NOT load. Move it to .mcp.json at the plugin root.');
}
const mcp = parsed['.mcp.json'];
if (mcp) {
  const servers = Object.keys(mcp.mcpServers || {});
  if (!servers.length) fail('.mcp.json declares no mcpServers, so the plugin installs with no MCP server wired');
  else pass(`.mcp.json wires ${servers.length} MCP server(s): ${servers.join(', ')}`);
}

// Every skill listed in the marketplace must exist on disk, and vice versa.
try {
  const mk = JSON.parse(fs.readFileSync('.claude-plugin/marketplace.json', 'utf8'));
  const listed = (mk.plugins?.[0]?.skills || []).map((p) => path.basename(p));
  const missing = listed.filter((s) => !dirs.includes(s));
  const unlisted = dirs.filter((d) => !listed.includes(d));
  if (missing.length) fail(`marketplace lists skills that do not exist: ${missing.join(', ')}`);
  if (unlisted.length) fail(`skills on disk missing from marketplace.json: ${unlisted.join(', ')}`);
  if (!missing.length && !unlisted.length) pass(`marketplace.json lists all ${listed.length} skills on disk`);
} catch { /* already reported above */ }

if (failed) {
  console.error(`\n${failed} packaging check(s) failed. Left alone, this ships a pack that installs and then does not work: skills that never load, an MCP server that never wires, or a version the install cache already believes it has.`);
  process.exit(1);
}
console.log('\nAll skills parse and are correctly registered.');
