---
template: prompt-template
version: 1.0.0
artifact: a filled-in prompt brief the agent compiles into prompt.md
use_when: a person wants to describe a new prompt by hand
variables: []
---

## How to use
Fill in what you know, leave the rest blank, and hand it back. Blank parts become multiple-choice questions. This section and the checklist are removed when the prompt is compiled.

# Prompt template: <name>
**Type**: [ ] agent system prompt [ ] one-off task prompt [ ] slash command [ ] skill file
**Runs in**: <Claude Code, Cowork, the API, another agent…>
**Status**: Draft

Fill in what you know, leave the rest blank, and hand it back. I'll ask
multiple-choice questions about anything blank or unclear.

## 1. Goal
What should the agent get done? One sentence.
>
Who uses the result?
>

## 2. Background
Facts the agent can't find on its own: team rules, names, links, definitions.
>

## 3. Inputs that change each run
| Name | What it is | Required? | Default | Example |
|---|---|---|---|---|
|  |  |  |  |  |

Commands and skills: what the person types after the command, and what to do if they type nothing.
>

## 4. Steps, in order
1.
2.

Tools it may use, in order, and what each one is for:
>

## 5. When things go off script
- Information it needs is missing:
- Two instructions conflict; which one wins:
- A tool fails or returns nothing:
- Nobody is around to answer:
- It's asked to do something outside this job:

## 6. Rules and limits
- Always:
- Never:
- Needs your OK first:
- Budget (time, tool calls, cost):

## 7. What it hands back
- Format (Markdown, JSON, a file at a path, a message):
- Where it goes:
- Sections, in order:
- Length:
- Leave out:

## 8. Examples
- A good result:
- A bad result, and why it's bad:

## 9. Checks before it finishes
- [ ]
- [ ]

## 10. When to stop, and handoffs
- Stop when:
- Never start:
- Hand off to another skill or agent when:

## Before you hand back
- [ ] The goal is one sentence with one outcome
- [ ] Every value that changes per run is in the Inputs table
- [ ] "Never" and "Needs your OK first" are filled, or marked none
