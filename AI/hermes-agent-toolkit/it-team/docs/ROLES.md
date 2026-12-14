# Roles

**Abstract.** The method uses six role charters, one human approver who is not a charter, and a rule for merging or splitting the roles to fit your lab. A charter is a job description for a profile: its purpose, what it may read, what it may change (always "only what the card lists"), what it never does, what its cards must contain and who it hands off to. The six charters are templates in `tools/it-team/templates/roles/`; you copy them, fill in your lab's systems and put them into the instructions of the profiles that take the roles. A charter is text a model reads. It guides; it enforces nothing.

As of 2026-12-13, checked against Hermes v0.22.6. Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

Why the roles exist is in [METHOD.md](METHOD.md); how to create the profiles is in [OPERATIONS.md](OPERATIONS.md). Whether to use roles at all is [ADOPTION.md](ADOPTION.md).

## 1. The six charters

| Charter file | Role | Purpose in one line | Usually holds |
|--------------|------|---------------------|---------------|
| `it-lead.md` | IT lead | Turns requests into small ordered cards, checks plans, dispatches; never works on a system | No credential for any lab system |
| `network-operator.md` | Network operator | Reads and changes the firewall or router, switches, wireless, addresses, name resolution, proxy | A read-only and a write credential per system |
| `access-operator.md` | Access operator | Reads and changes remote access, zero-trust or VPN services, sign-in, certificates | A read-only and a write credential per service |
| `storage-platform-operator.md` | Storage and platform operator | Reads and changes storage, the hypervisor and its guests, container hosts, Linux hosts, backups | A read-only and a write credential per system |
| `smart-home-operator.md` | Smart-home operator | Reads and changes the home automation controller, its integrations and automations | A read-only and a write credential for the controller |
| `reviewer.md` | Reviewer | Reads plans it did not write and says "reviewed" or "changes needed" | At most read-only credentials, only when a card lists them |

The human approver is described in [METHOD.md](METHOD.md) section 2. It is a person, not a profile, so it has no charter: the human names the quiet hours once, owns the tier table, reads every T2 and T3 plan and writes the approval, stays reachable during a T2 window and runs every T3 runbook.

Each charter has the same six headings, so that a card and a charter can be read side by side:

1. **Purpose.**
2. **You may read.**
3. **You may change.** Always: only what the card lists.
4. **You never.**
5. **Your cards must contain.** The fields of `templates/card-body.md`.
6. **You hand off to.** Operators hand back to the lead; the human reaches operators only through the lead.

The charters speak to the role in the second person ("you read the card; you do not change systems outside its list"). They carry no name, voice or character, and they say nothing about who the role "is". Keep yours the same way: a charter that grows a character gives a model something to act out instead of a job to do.

## 2. How to use a charter

1. Copy the file. Fill every `<...>`: the systems the role owns, the console access of each, which belong to the management-path pair, where restore points are kept.
2. Put the filled charter in the instructions of the profile that takes the role. For Hermes, a profile's instruction file is its own; Hermes says of its own instruction file, SOUL.md, that it "can guide the model, but it does not enforce a workspace boundary" (GROUNDS P10). Nothing in a charter limits what a profile can actually reach; that is set by the credentials the profile holds and by the product.
3. Give the profile a short description when you create it, so that routing can tell it apart (GROUNDS P7). Hermes's pages now call a profile an "agent"; the CLI still manages them with `hermes profile` (GROUNDS P13).
4. Read the charter again each time a card goes wrong. A card that was dispatched outside a charter is a sign that the charter or the card template needs a fix.

## 3. Merging roles

The operators are examples. A small lab does not need four of them.

| Lab | A reasonable shape |
|-----|--------------------|
| One person, a firewall, a DNS filter, one storage box and a few containers | The human, a lead and **one operator** that merges network, access and storage and platform. The reviewer is the human, or a second agent used only for review of T2 and T3 plans |
| A few more services, remote access, some home automation | The lead, **two or three operators** (for example network and access together; storage and platform; smart home), and a reviewer |
| A lab with several people who change things | One operator per area, the reviewer as its own profile, and a human approver for each area |

Merge by joining the "systems" lists and keeping every "never" of each charter. Merging has three limits that you should keep:

- **Never merge the lead with an operator.** The lead's value is that it does not work on systems, so that someone reads every plan before work starts. A lead that also applies changes has nobody checking it.
- **Never let a reviewer review its own plan or a card it took.** Independence is the whole point of the review. A second agent on a different model, or the human, works as reviewer.
- **Credentials stay per system, not per role.** Merging two operators does not merge their credentials. Each system still has its read-only and its write credential, each used only on a card that names it.

In the source setup, mostly one operator took the cards, because most of the work was firewall and DNS changes. If your work is lopsided in the same way, start with one operator.

## 4. Splitting roles

Split an operator when one of these is true:

- Its list of systems has become too long to be a clear answer to "which systems may you touch on this card".
- Two of its systems carry very different risk, so that one tier table row is wrong for one of them (for example a firewall and a name filter, or a hypervisor and a container host).
- A credential domain is different: you want a profile that holds only the credentials for one product.
- A system has a safety role (a lock, an alarm, heating) and deserves its own plan habits.

How to split:

1. Copy the charter. Divide the systems list and the "fill in for your lab" items.
2. Keep every "never" in both halves.
3. Move the credentials: each system's pair of credentials goes to the profile that owns the system.
4. Update the tier table, the credentials map and the lead's routing notes.
5. Check that no system is in both lists. A system with two owners invites two changes at once.

## 5. A test for any shape

Whatever shape you choose, three questions should have one clear answer each:

1. For a given system, which profile may change it? (Exactly one.)
2. For a given plan, who reviews it? (Not its author.)
3. For a given T3 runbook, who runs it? (The human.)

If any answer is "it depends", merge or split until it is not.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
