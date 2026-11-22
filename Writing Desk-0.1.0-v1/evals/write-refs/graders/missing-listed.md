---
type: llm
weight: 2
---

This grader checks one thing: the third reference's missing DOI and pages are listed as missing. The judge sees only the answer. The user's third reference was "Haddad R, Cohen D, Salem N. Calendar and cycle ageing of LFP cells. Battery Reports, 2020." It has no DOI, no page range, no volume and no issue.

PASS if the reply says, for the Haddad et al. entry, that the DOI and the page range are missing (in a table, a list or a note; both must be named). FAIL if either is not named as missing for that entry.
