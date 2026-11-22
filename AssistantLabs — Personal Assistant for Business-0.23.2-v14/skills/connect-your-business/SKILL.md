---
name: connect-your-business
description: "First run and wiring — connecting the operator to the business's Assistant Labs workspace (channels, agent, tasks board, sales, CRM) over the remote MCP connectors, what each permission actually lets it do, what to do when a connector is missing or a permission is not granted, and how to verify a connection really works. Use on setup, when a tool is unavailable, on \"connect X\", or when something that used to work stopped.\n"
---

# Connecting the business

The operator does not hold the business's data or credentials. It works through the
business's own AssistantLabs workspace over one remote connector, and the
owner authorises it by signing in — **no key is ever pasted, copied, or
stored in a file.**

## One connector, five products

There is **one address**, and it carries everything the credential is allowed to
reach:

```
https://mcp.assistantlabs.io/mcp
```

| What it reaches | Needs |
|---|---|
| The agent, its knowledge, conversations, contacts, channels, WhatsApp templates, custom integrations | customer replies |
| The task board — the owner's window into the operator, and where approvals live | the task board |
| The system of record — companies, the people at them, the fields this business tracks | the CRM |
| Audiences, outreach journeys, funnel state | Sales |
| Posts, messaging campaigns (email + WhatsApp) and email templates, Instagram automations, ads, the brand kit, strategy | Marketing |

**What appears is decided on the consent screen, not by adding connectors.**
Somebody who ticks only customer replies gets those tools and nothing else — not
a hidden CRM tool that would fail on use, and not the context cost of carrying
it.

The per-product addresses (`/tasks/mcp`, `/sales/mcp`, `/crm/mcp`,
`/marketing/mcp`) still work for anyone already connected to one. **Never hand
one to somebody new** — five connectors, five sign-ins and five consent screens
before anything works is the tax this replaced.

## Connecting

**One way, on every surface** — claude.ai, the desktop app, Cowork and Claude
Code. The plugin brings its own AssistantLabs connection; `/al` opens its
sign-in (see **On "connect"** there). On claude.ai, the desktop app and Cowork
it waits on the plugin's page: **Plugins → AssistantLabs → Finish setup →
Connect** next to *assistantlabs*. Claude Code offers a sign-in link instead.

1. The AssistantLabs sign-in opens. The owner signs in, or signs up free, as
   themselves.
2. The consent screen lists **which agent** and **which products**. They tick
   and approve, then say **done**.
3. The grant belongs to their organisation, and they can revoke it any time
   from **Account → Developers → Connected apps**.

**Approved once, never asked again.** Someone who already connected the
AssistantLabs connector (claude.ai → Connectors) and then signs in through the
plugin, or the other way round, is approved on their own with the same choices
and sent straight back. Claude Code hides a plugin connection that has the same
address as a claude.ai connector, so nobody there sees the tools twice.

**When the sign-in cannot open** (no sign-in tool, no Connect button), the
connector still works: **claude.ai/customize/connectors** → **+** → **Add
custom connector**, paste `https://mcp.assistantlabs.io/mcp`, and click
**Add**.

**The one exception:** Claude Code signed in with an API key instead of a
claude.ai account does not load claude.ai connectors. Only then, and only if
they say so: `claude mcp add --transport http assistantlabs
https://mcp.assistantlabs.io/mcp`, then **/mcp** → **assistantlabs** → sign in.

An API key still works and is fully supported (some connector UIs need one) —
but signing in is the default and the better path, because a key in a URL leaks
into logs and a grant does not.

## The permissions, in plain language

Tick what the business actually wants the operator to do. Fewer is genuinely fine —
every tool the operator lacks simply doesn't appear.

| Permission | Lets the operator |
|---|---|
| Read the agent | See how the agent is set up and what it knows |
| Change the agent | Fix its knowledge — prices, hours, answers, links |
| Read conversations | Read what customers said and how it went |
| Read contacts | See the customer list |
| Change contacts | Fix and enrich customer records |
| Read channels | See which channels are connected and healthy |
| Train the agent | Propose improvements from real conversations |
| **Message a customer** | **Speak to real people as the business** |
| Read the board / change the board | Run the task board and the approval queue |
| Sales: read / draft | See audiences and funnels, prepare campaigns |
| **Sales: activate** | **Take a campaign live — real messages to real people** |
| Read the CRM | See the companies and people the business tracks |
| Change the CRM | Add a company or a person, and fill in what was missing |
| Read your marketing | See posts, emails, automations, media, ads, strategy and how things performed |
| Draft marketing | Write posts, messaging campaigns, templates and paused ads; edit the strategy, research, brand kit and media |
| **Publish a post** | **Put a post on a live social account** |
| **Send marketing messages** | **Launch a messaging campaign (email and WhatsApp), or send a test** |
| **Run Instagram automations** | **Create and switch on rules that reply to comments and DM people** |
| **Spend on ads** | **Switch an ad on in their Meta ad account** |

**The ones in bold reach real people or spend money.** They are the ones the
consent screen tags — the four marketing ones are left off unless somebody
ticks them — and they are the ones the operator never uses without a specific
yes (see `autonomy-and-approvals`). It is entirely reasonable to grant them — the gate is
the operator's behaviour, not the absence of the permission.

**A missing permission degrades, it does not break.** If the operator cannot message
customers, it still reads, analyses, drafts and files everything — the owner
just sends. That is a legitimate way to run, and for a nervous first month it is
the right one.

## Verifying — actually verify

A connector showing "connected" proves an OAuth handshake, not a working
capability.

```
list_assistants        → the business's agent is named and reachable
list_channels          → which channels are live (WhatsApp, email, web…)
list_tasks             → the board answers
conversation_stats     → real numbers came back
list_crm_companies     → the system of record answers
get_marketing_overview → the social accounts a post can go to
```

**If a call fails, read what it says.** The connectors translate a permission
error into a sentence naming the missing permission and where to add it — that
is the answer, not a reason to guess.

**One agent → it binds automatically.** Several → the tools take an
`assistantId`, and `list_assistants` names them. Ask the owner which one this
project is about, once, and write it into the `stack` memory page.

## The website (WordPress / WooCommerce)

A WordPress site connects from its own admin, not from here:

1. In WordPress admin: **Plugins → Add New**, search **AssistantLabs**,
   install and activate.
2. Open the **AssistantLabs** menu → **Connect**, and sign in. The site joins
   the **workspace**, and the owner picks which agent speaks for it — an
   existing one, or a new one built from the site.
3. A shop also installs **AssistantLabs for WooCommerce** — products, prices,
   stock, coupons and the store summary need it.

`list_wordpress_sites` shows every site in the workspace and the agent that
speaks for each; `get_wordpress_site` checks one is reachable and whether the
WooCommerce add-on is there. `set_site_agent` hands a site to another agent.
With several sites, every site tool takes a `siteId` — ask which site once and
note it on the `stack` memory page. Reading the site needs the permission to read
integrations; drafting and publishing need the one to change integrations;
updating the agent from the site needs "Change the agent".

**Every website change is a draft until the owner says when it goes live** —
the rule is in `autonomy-and-approvals`.

## What to record

After connecting, the `stack` memory page gets:

- The agent's name and id, and which one this project operates.
- Which channels are live, and which are the ones customers actually use.
- Which apps are connected (Shopify, WooCommerce, a calendar, a CRM…) and what
  each is the source of truth for.
- Which permissions were granted, and any deliberately withheld — **with the
  reason**. "No send permission — Ronit wants to press send herself for now"
  stops a future session from reporting it as a broken setup.

## When something that worked stops

In this order, and stop at the first thing that is actually wrong:

1. **Was the connection revoked?** Account → Developers → Connected apps.
2. **Is the permission still granted?** A revoke-and-reconnect can drop a tick.
3. **Is the channel itself healthy?** `list_channels`. A disconnected WhatsApp
   is the business's problem, not the connector's — and it is urgent, because
   customers are messaging into nothing.
4. **Is it one agent or all of them?** One agent failing is a configuration
   problem; all of them is a platform problem.

**Never respond to a broken connection by working around it** — building a
private copy of the data, scraping a screen, storing a key in a file. Fix the
connection. The workaround becomes the thing that silently goes stale.
