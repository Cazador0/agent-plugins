# Required completion gate

Instructions in `AGENTS.md` help sessions discover policy. Enforced completion requires an existing trusted CI/ledger transition to call the protected controller. Run the installed controller from a protected path with the appropriate token and matching selected worktree:

```bash
python3 /protected/jev-agent-harness/workctl.py \
  --repo /controller/selected-worktree \
  --state /protected/workflow-state \
  audit --gate complete
```

Exit 0 means every registered `.agent-contracts/stories/*.json` passed. Exit 1 means a gate failed, including an empty story directory. Exit 2 means invalid configuration, input or inaccessible evidence. Read the JSON output for the exact failures.

Configure the existing branch protection/work ledger to require this check before completion or merge. Bind the check to the candidate's exact commit. The audit rejects a different current head or changed story/policy. Do not import controller state, approvals or logs from a pull request, and do not execute the candidate's modified validator as the authority.

The controller currently binds an absolute selected worktree path. A generic hosted runner that checks out another directory cannot reuse that state by copying files; it needs a trusted host-side call/adapter or its own explicitly provisioned controller. This kit does not claim that adapter is deployed.

The audit covers registered stories, not arbitrary undocumented work elsewhere. Repository policy must require a registered story for every governed change, and the factory/SCM integration must prevent unregistered completion. Protect the controller installation, policy, state, actor provisioning and completion-check configuration from worker edits. A Git hook alone is bypassable and is not supplied as an enforcement boundary.
