# Worked example: an invented lab

Everything here is invented: the names, the addresses (the documentation range 192.0.2.0/24) and the domain (`example.com`). No real lab, product account or credential is described. The records show the shape the checker looks for; they are not advice about any product.

The invented lab:

| Name | Role | Address | Runs |
| --- | --- | --- | --- |
| `hv-alpha` | hypervisor | 192.0.2.10 | the router below as a virtual machine |
| `rtr-alpha` | router and firewall | 192.0.2.1 | OPNsense |
| `dns-alpha` | DNS filter | 192.0.2.53 | AdGuard Home |
| `proxy-alpha` | reverse proxy | 192.0.2.80 | Nginx Proxy Manager |
| `nas-alpha` | storage box | 192.0.2.20 | TrueNAS |

The management-path pair of this lab is `rtr-alpha` and `hv-alpha`: if either fails, nobody can reach the rest.

| Files | Tier | What it shows |
| --- | --- | --- |
| `2026-11-03-dns-rewrite-PLAN.md` and `-APPLY.md` | T1 | one reversible change on one system |
| `2026-11-10-firewall-rule-PLAN.md` and `-APPLY.md` | T2 | a change on the management path: console access, a pair, four reviews |
| `2026-11-17-hypervisor-upgrade-PLAN.md` | T3 | prepared by an agent, run by a human; no apply record exists until the human has run it |

Check them all:

```
python3 -I -B tools/it-team/plancheck.py tools/it-team/example/*-PLAN.md tools/it-team/example/*-APPLY.md
```
