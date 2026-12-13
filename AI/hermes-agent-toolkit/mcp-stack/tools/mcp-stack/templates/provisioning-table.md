# Provisioning table (template)

One row per profile, one column per server. Each cell: `on` or `off`, then a reason in a few words.
Every name here is a changeable example.

| profile | server-one | server-two | server-three |
|---|---|---|---|
| profile-a | on: why this profile needs it | off: why it does not | on: why |
| profile-b | off: why not | on: why | off: why not |

Notes: a server that is `off` everywhere is a candidate for removal; a server `on` everywhere is worth a second look. Record the date, the Hermes version and who changed what. Read the audit matrix first (`mcpmatrix.py`); this table records what you decide, not what the matrix finds.
