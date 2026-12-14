# PLAN <short title of the change>

<!-- Unfilled on purpose: plancheck.py rejects this file until every value below is real.
     Copy it to runbooks/<domain>/YYYY-MM-DD-<slug>-PLAN.md, fill it in, then run plancheck.py on the copy.
     A fill-in value goes where the angle brackets are; delete these comments when you are done. -->

Tier: T1 | T2 | T3 (write exactly one; when unsure, round up)
Executor: <the profile that will apply it; for T3 write: human>
Window: <when the change may be applied; the human names the quiet hours once>
Management path: yes | no (write exactly one)
Management-path pair: yes | no (write exactly one)
Console access: <how a person reaches the system if the network path breaks; needed when Management path is yes and the tier is not T3>
Approval: pending (T2 and T3 only; later: granted by <name> <YYYY-MM-DD>)

## Objective
<what should be true afterwards, in one or two sentences>

## Restore point
<what is saved before the change, where it is, and how it is brought back>

## Blast radius
<which systems, users and services this touches, and what else could notice>

## Backout
<numbered undo that a person could follow at 2 a.m., in the order to run it>

## Verification
<how to see that the change worked, and how to see that nothing else changed>

## Steps
1. <one action on one system>

## Reviews
<only when Management-path pair is yes: at least four numbered items, in order: 1 the lead's checklist, 2 an independent plan review, 3 a dry-run review of the exact calls and objects, 4 the human's approval>
