# Decision table (template)

Answer each question yes or no from what you can observe; count the yeses. Unknown counts as no. Copy this table, fill the Evidence column, and apply the rule below.

| # | Question | Yes / No | Evidence (a command you ran, or a fact you were told) |
|---|----------|----------|-------------------------------------------------------|
| 1 | Do you run more than one Hermes profile? | | `hermes profile list` |
| 2 | Is there more than one MCP server under consideration? | | `hermes mcp list` |
| 3 | Do profiles do different work, so they need different servers? | | Ask; look at the audit matrix |
| 4 | Would a wrong tool choice cost something real (mis-pick, key exposure)? | | Ask |
| 5 | Is there a human who will read and correct the provisioning table? | | Ask |
| 6 | Do servers change slowly enough that a table stays true for weeks? | | Ask; count recent config changes |
| 7 | Is at least one server big enough that its full schema matters? | | `mcpsize.py` on each server; compare with the reference figures |
| 8 | Is a simpler thing already failing in a way you can name? | | Ask; `hermes skills list` |

**Recommendation.** Count the yes answers.

| Yes answers | Recommendation | What it means |
|-------------|----------------|---------------|
| 0 to 3 | Do not adopt | The upkeep will cost more than it returns |
| 4 to 6 | Minimal first step | Audit (read-only), optionally write the provisioning table; answer again later |
| 7 or 8 | Adopt fully | A fair fit; add it one ladder step at a time |

**Override.** The answer is "do not adopt", whatever the count, if question 1 is no (one profile: nothing to provision between), if question 5 is no (nobody to keep the table), or if questions 3 and 8 are both no.

**Report format.** Recommendation first, then the table, the reasons, the unknowns and the first step if there is one.

These thresholds are defaults. A person may weigh the questions differently; if so, use theirs and say that you did.
