#!/usr/bin/env node
'use strict';

// PreToolUse hook (matcher: Bash). Blocks destructive git commands before they run,
// as a harness-level backstop to the confirm-before-destructive-action discipline
// the skills already prompt for — catches the case where the model forgets to ask.
// Adapted from mattpocock/skills' git-guardrails-claude-code (MIT), ported to Node
// so it doesn't need `jq` on the PATH (this plugin's other hook, session-start.js,
// is already Node for the same cross-platform reason).

const DANGEROUS_PATTERNS = [
  /\bgit\s+push\b/,
  /\bgit\s+reset\s+--hard\b/,
  /\bgit\s+clean\s+-f/,
  /\bgit\s+branch\s+-D\b/,
  /\bgit\s+checkout\s+(--\s+)?\.\s*(?:$|[;&|])/,
  /\bgit\s+restore\s+(--\s+)?\.\s*(?:$|[;&|])/,
];

function readStdin() {
  return new Promise((resolve, reject) => {
    let data = '';
    process.stdin.setEncoding('utf8');
    process.stdin.on('data', (chunk) => { data += chunk; });
    process.stdin.on('end', () => resolve(data));
    process.stdin.on('error', reject);
  });
}

async function main() {
  let input;
  try {
    input = JSON.parse(await readStdin());
  } catch {
    process.exit(0); // malformed input isn't this hook's problem to enforce
  }

  const command = input?.tool_input?.command;
  if (typeof command !== 'string') process.exit(0);

  const hit = DANGEROUS_PATTERNS.find((pattern) => pattern.test(command));
  if (hit) {
    process.stderr.write(
      `BLOCKED: "${command}" matches a destructive git pattern (${hit}). ` +
      `Sixth Sense's hook does not have authority to run this — ask the user to run it themselves if it's actually needed.\n`
    );
    process.exit(2);
  }

  process.exit(0);
}

main();
