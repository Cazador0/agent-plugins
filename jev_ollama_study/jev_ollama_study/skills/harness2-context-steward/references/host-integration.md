# Host integration

## Factory governance and portable skill hosts

Apply the accepted project factory policy in `factory-policy.md`; install the complete portable folder in each configured host's documented global skill location. For native Zed the supplied research uses `~/.agents/skills/harness2-context-steward/`; discover and verify the installed Zed version's support before changing configuration. Copy the whole skill, including references, templates and scripts. A personal ChatGPT installation does not install files on the user's Zed computer or remote containers.

Merge `templates/session-policy.md` into existing global instructions only within the user's authorization. Preserve prior instructions and conflict precedence. Apply the same reviewed folder/policy in each independently configured engineering container. Skill discovery advertises a capability; it does not force execution on every turn. Zed's native Agent threads and Terminal Threads have different configuration ownership. Do not invent a native session-start shell hook.

Use a global task or a skill invocation for first substantive repository work. Keep lazy scanning tied to the explicitly selected folder. Refresh when source/branch/instructions change. Remote worktrees require the tools and state on the correct host; a local absolute path is not automatically valid on a remote machine.

Use `session.py start --root <selected-root> --state <external-new-run> --objective <task> --phase <phase> --host <host>` as the shared first-turn tool. `resume` revalidates that exact run; it never silently scans a different folder or branch. Merge the short session-policy template into each host's own established global instructions to request activation in ordinary coding sessions. Treat that as host configuration, distinct from installing the portable skill in ChatGPT. The tool makes no model calls and supplies no background watcher.

## Harness²

Example export, with source checkout and baseline explicitly selected:

```bash
python3 "$S/scripts/harness2_bridge.py" \
  --harness2-root "$HARNESS2_SOURCE_ROOT" --substrate cx \
  --base-tree "$BASELINE_HARNESS" --out "$RUN/harness-cx" \
  --report "$RUN/harness-cx-export.json"
```

Use `oc` for OpenCode. Omit `--base-tree` only when deliberately creating a new minimal candidate tree. Existing exports are never overwritten; compare candidate versions rather than replacing them silently. The bridge does not change the analyzed repository or deploy a candidate. A new task family still needs an upstream `BenchmarkAdapter`/launcher; exporting a skill does not create that adapter.

To include extension-approved lessons, pass `--memory-store`, `--manifest`, `--domain` and `--mode agg|seq`. Namespace mismatches, stale source/decisions, expiry and revocation prevent reuse. Always-on limits can reject an oversized memory set. Review and select fewer scoped rules rather than weakening constraints or truncating them.

Normal resources are packed under the skill's flat `scripts/resources.json` because upstream's editable surface excludes ordinary reference/template directories. The bridge rewrites local reference links to resource keys and preserves readable access through `contextctl.py resource`. It validates decoded resources before serialization and all final paths after export, then verifies the exact tree round-trip.

Do not load internal experiment verdicts, benchmark answers or hidden tests into source material offered to the improver. Native selection, reflection and `Library.add` remain the upstream owner's responsibility. This extension provides context tools and reviewed candidate input, not a second unrestricted scheduler.

## Spec Kit

Discover `.specify/`, the live constitution, active feature pointer/integration metadata and actual generated commands. Keep `specs/<feature>/` and `.specify/` distinct. Do not reinitialize an existing repository or overwrite managed skills to add context retrieval. Use a supported preset to augment an existing phase, or an extension for a new command, after checking the installed version's capabilities.

Use `templates/speckit-preamble.md` as the retrieval policy text, not as a version-specific manifest. It intentionally avoids assuming a preset schema or installed command naming convention. Preserve `analyze`'s read-only contract and `checklist`'s requirements-quality role. Code against intent belongs to implementation verification/convergence unless the actual installed command explicitly specifies otherwise.
