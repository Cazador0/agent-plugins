# hone in practice — one idea, three runs

A person asks Claude Code for "a nice, tactile, modern personal-finance app —
credit-card spending, invoices, and budgets — that doesn't look AI-generated."
Everything on this page comes from that one prompt: a baseline build got it
verbatim, a `/hone:design` build got it plus a locked taste pack, and
`/hone:audit` judged the baseline after the fact. Same build model, one run
each, no retouching outside what the skills produced.

## /hone:design — same prompt, with a pack

Starting fresh, run `/hone:design` before any code. It read the idea, asked
three taste questions, then rendered five named directions as real HTML/CSS —
palette, type pairing, sample voice lines, and one signature motion move each:

![Four of the five explored directions, each a different worldview for the same home screen](examples/design--directions.png)

*Left to right: Billfold (leather and letterpress), Receipt (thermal roll and
rubber stamp), Almanac (field notebook and ink), Risograph (overprint zine).
One pick locked the pack: a 47-line `design/DESIGN-SYSTEM.md` and a 30-line
`design/VOICE.md` that the build session cited by path.*

What that changes in the built app — baseline from the verbatim prompt on the
left, same prompt built to the pack on the right:

![Dashboard: baseline vs pack build](examples/design--overview--before-after.png)

*The baseline is clean shadcn defaults: white cards, one green accent,
interchangeable stat tiles. The pack build commits to its worldview — paper
surfaces, a leather sidebar, serif margin notes, every amount in mono, red
reserved for money events.*

![Invoices: baseline vs pack build](examples/design--invoices--before-after.png)

*Status treatment: the baseline uses the tinted pills every dashboard uses.
The pack renders PAID / SENT / OVER as rubber stamps, the app's one loud
element under its material rules.*

Motion is named in the pack, so builds and audits can refer to it. This is
STAMP — the move for money events, here on "Mark paid":

![Marking an invoice paid fires the STAMP move](examples/design--mark-paid--stamp.gif)

## /hone:audit — your existing app

For an app that already exists, `/hone:audit` judges what a user actually
sees. A scoped run on the baseline (dashboard + invoices) inventoried the screens from
code, took 28 stabilized shots covering a 23-cell coverage matrix (viewport ×
state, desktop + 390px mobile; tall screens get a full-page shot too), ran an
axe scan per screen, and wrote a
16-finding spec — every finding pinned to file:line with an Accept check a fix
session can verify. Verdict: 0 P0, 6 P1, 6 P2, 4 P3. A fix session applied the
top five findings; two of them:

**F-02 — the legend that lied.** The dashboard's category legend rendered
every percentage and dollar amount past the card's right edge: present in the
DOM, invisible at 1440×900. The audit caught it by measuring span geometry
against the card edge (the fix's Accept check re-measures it).

![Category legend: values off-canvas before, visible after](examples/audit--legend--before-after.png)

**F-01 — the unreachable columns.** On a phone, the invoice table's Amount and
Status columns were clipped by an `overflow-hidden` container that ignored
swipes. The fix (`overflow-x-auto` + a min-width) makes them scroll into
reach.

![Mobile invoice table: clipped before, scrollable after](examples/audit--mobile-table--before-after.png)

The other applied fixes: a dialog that overflowed on long client emails,
unlabeled Qty/Rate inputs (axe critical), and a status-badge contrast token
that failed WCAG everywhere it appeared.

## The loop — re-audit after the fixes land

Audits are built to be re-run. The pack build went through the full loop:
audit → fix session → audit again. Gripes seed the judge between runs — the
owner's "the card tiles read as a brown theme, not real cards; a real wallet
has a coral Monzo, a gold Amex" went into `audit/GRIPES.md` and came back
verdicted. The second run archived the first, re-derived the coverage matrix
from the changed code (23/23 cells, 4 axe scans, 0 violations), pixel-diffed
every same-named shot against the archive, and adjudicated all 10 changed
pairs:

![Insights: first audit's thin page before, the post-fix dashboard after](examples/audit--insights-rerun--before-after.png)

*Left: run 1 — two stacked margin notes, an unlabeled chart, amounts-only
categories, no cards. Right: after the fix session — quantified trend note,
chart values on a baseline, % shares, a coral Monzo card face with
identity-swatch idle rows. Every prior finding verified landed; three stable
gripes retired.*

The re-run also caught what eyes can't. The new category list summed £322.52
while the month's spend was £337.52 — a £15 transaction in a category without
a budget entry was invisible in "Top categories," and every percentage used
the wrong denominator (the spec's one P0, found by cross-checking the module
against the ledger). And one fix-induced regression: the accounts module the
first audit asked for landed above the kept-figure hero and pushed it below
the 390px fold. Run 2's spec: 16 findings, 1 P0 · 5 P1 · 7 P2 · 3 P3, each
pinned to file:line with an Accept check.

---

Install is two commands on Claude Code — see the [install matrix](../README.md#install)
for eight other harnesses.
