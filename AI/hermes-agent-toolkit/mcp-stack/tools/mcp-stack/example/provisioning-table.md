# Example provisioning table (invented)

Four invented profiles and four invented servers. Nothing here describes a real setup.

| profile | docs-server | code-index | web-search | notes-local |
|---|---|---|---|---|
| coordinator | on: looks up library docs for plans | off: never reads code | on: checks outside facts | on: reads the local notes |
| builder | on: needs current API docs | on: navigates the code it edits | off: no outside access needed | off: not its source |
| reviewer | on: checks claims against docs | on: reads code under review | off: no outside access needed | off: not its source |
| operator | off: does not write code | off: does not read code | off: no outside access needed | on: reads the local notes |
