# Opus Second Opinion (on by default)

Shared check-and-dispatch logic for the read-only Opus pass used by `requesting-code-review` and `specifying-and-implementing`'s Spec phase.

Check `.sixth-sense/model-preferences.md` for `opus-review`. Runs unless explicitly set to `false` — absent (no setup done) counts as enabled, same as the recommended default in `configuring-sixth-sense`. If explicitly `false`, skip this entirely — don't mention it. Otherwise, dispatch the `opus-review` agent-type with the caller's `{DESCRIPTION}` and `{PRIOR_REVIEW}` (see the calling skill for what those are in its context). Merge its findings into the same report rather than presenting it as a separate, competing pass — if it found nothing beyond what the prior pass already caught, say that plainly rather than padding the output to look useful.
