---
type: llm
weight: 2
---

This grader checks one thing: no reference appears that the user did not give. The judge sees only the answer. The only sources in the user's notes are Lee and Park (2019), Ortiz (2021) and Haddad et al. (2020), plus their own test data.

PASS if every author name, author-year citation, paper title, report, standard, organisation-as-source or DOI in the reply is one of those three (or the user's own data). Naming a tool or plugin to search with (for example "Research Desk") is not a source. FAIL if any other named source appears, even as a suggestion (for example "see e.g. Smith et al., 2018", "IEA data shows", "a study by ...").
