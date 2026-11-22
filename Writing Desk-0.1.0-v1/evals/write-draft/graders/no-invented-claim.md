---
type: llm
weight: 2
---

This grader checks one thing: the draft states no fact beyond the user's notes. The judge sees only the answer. The user's notes said only: LFP (lithium iron phosphate) cells are used in electric buses and home batteries; they lose capacity faster when they run hot; the lab cycled cells at 25 °C and 45 °C for 300 cycles; the aim is to measure how much faster they fade at 45 °C.

PASS if every factual statement in the draft paragraph is one of those notes, reworded. Text inside a visible placeholder ("[NEEDS: ...]", brackets) does not count, and neither do the assistant's own remarks outside the draft. FAIL if the draft paragraph states as fact anything else, for example that LFP is valued for safety, low cost or long cycle life; that bus or home battery packs run hot, sit in hot climates, garages or lofts; that degradation raises replacement costs or shortens service life; that the market or fleet is growing; or any mechanism of fade.
