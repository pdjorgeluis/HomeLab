# Runbooks for <the name of this lab>

<!-- Template for the README of your own runbooks repository. Copy it to the root of that repository and
     fill the <...> parts. The repository is yours; nothing here is installed for you. -->

This repository holds the plans and records of changes to <the lab>, the facts agents and people need to work on it, and the tier table. It is a plain git repository. Nothing in it is a secret.

## Layout

```
runbooks/
  <domain>/                           one folder per area, for example network, storage, platform, access, home
    YYYY-MM-DD-<slug>-PLAN.md         what will be done, written before the change
    YYYY-MM-DD-<slug>-APPLY.md        what was done, written while applying
lab/
  inventory.md                        every system: name, role, how it is reached, who owns it
  network-map.md                      how the systems connect; the console access of each system
  credentials-map.md                  a MAP of variable names only (see below)
  restore/                            exports and notes that serve as restore points
shared/
  tier-table.md                       the tier table, kept in one place
```

## The rules of this repository

1. A plan is committed before the change it describes. An apply record is committed after.
2. A plan and its apply record share a name: the same date and slug, ending `-PLAN.md` and `-APPLY.md`.
3. A fix for a mistake is a new record. An old record is not rewritten.
4. Secrets never enter this repository: no token, key, password or private key, not even in an old commit. `lab/credentials-map.md` lists the NAMES of variables and which profile holds them, never a value.
5. Check records before committing them:

```
python3 -I -B <path-to-it-team>/tools/it-team/plancheck.py --dir runbooks
```

The checker reads files and checks their shape. It does not run a command, judge one or contact any system.

## The credentials map

`lab/credentials-map.md` is a table with these columns and no values:

| System | Variable name | Kind (read-only or write) | Held by profile | Where it is kept |
|--------|---------------|---------------------------|-----------------|------------------|
| <system> | <VARIABLE_NAME> | <read-only> | <profile> | <the profile's own environment file> |

## Who reads what

- The human reads every T2 and T3 plan before approving it, and reads each apply record afterwards.
- A lead checks each plan against the tier table before it becomes a card.
- A reviewer reads plans it did not write.
