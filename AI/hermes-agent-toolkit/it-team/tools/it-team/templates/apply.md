# APPLY <short title of the change>

<!-- Unfilled on purpose: plancheck.py rejects this file until every value below is real.
     Copy it to runbooks/<domain>/YYYY-MM-DD-<slug>-APPLY.md next to its plan, fill it in while you apply,
     then run plancheck.py on the copy. -->

Plan: <file name of the plan this applies, ending -PLAN.md>
Tier: T1 | T2 | T3 (write exactly one; the same as the plan)
Executed by: <the profile or person who applied it; a T3 plan is applied by: human>
Restore point: <what was saved before the change and where it is>

## Executed
- <what was done on which system -> result: what came back>

## Post-state
<what is true now, as read from the system>

## Live re-check
<read the system again some time after the change, and write down what you saw>

## Deviations
<anything that differed from the plan, or: None.>
