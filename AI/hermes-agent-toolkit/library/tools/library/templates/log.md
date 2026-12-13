# Log

An append-only record, one entry per action, in the form `## [YYYY-MM-DD] action | subject`. Actions: ingest, update, query, lint, create, archive. Because every entry starts the same way, `grep "^## \[" log.md | tail -5` shows the last five.

## [{{DATE}}] create | library scaffolded
