# M2: how Hermes presents MCP tools to the model (v0.22.6 source, read-only)

Paths are relative to the Hermes v0.22.6 source tree unless noted.

## Answer
Both routes share ONE tool-list builder, so MCP tools are NOT sent in full by default. By default
(setting `tools.tool_search.enabled: auto`, which currently behaves as `on`) every MCP tool
(and plugin tool, plus a curated list of cold core tools) is REPLACED in the model-visible list
by three bridge tools, tool_search / tool_describe / tool_call, and the bridge's description
embeds a catalog listing (server-grouped name + first sentence, capped near 4000 tokens).
Full schemas of a deferred tool are fetched only when the model calls tool_describe/tool_search.
The setting `tools.tool_search.enabled: "off"` restores "all tool schemas in full on every request".
The two profile configs examined contain no `tool_search` key, so the default applies.
Related keys (hermes_cli/config_defaults.py, DEFAULT_CONFIG["tools"]["tool_search"]):
enabled (auto|on|off), threshold_pct 5, listing (auto|on|off), listing_max_tokens 4000, defer (list).

## Shared builder (both routes)
- model_tools.py, `get_tool_definitions(...)` (≈ lines 494-535): last step calls
  tools.tool_search.assemble_tool_defs(...) unless enabled == "off".
- tools/tool_search.py: `assemble_tool_defs` (l.344), `classify_tools` (l.177),
  `is_deferrable_tool_name` (l.150: MCP toolsets "mcp-*" and plugin tools are deferrable; core tools are not),
  `should_activate` (l.204: any deferrable tool activates; "auto" == "on"),
  `listing_token_budget` (l.216).
- agent/agent_init.py l.1035: `agent.tools = agent_tool_surface(agent, model_tools.get_tool_definitions(...))`.

## (a) Claude-subscription route
- directsdk.py in the Claude-subscription provider plugin (a local plugin, not part of stock Hermes), `request_body(kwargs)` (l.255-366):
  takes the already-assembled `kwargs['tools']` (OpenAI function format) and re-emits each as
  `{'name': 'mcp__hermes__' + name, 'description', 'input_schema'}` plus an inert MCP manifest
  (l.341-364). It adds nothing and removes nothing: it sends whatever the shared builder produced,
  i.e. with default settings the bridge tools plus listing, not 114 full MCP schemas.
- `_run` (l.777+, env set at l.808) sets `ENABLE_TOOL_SEARCH='false'` for the Claude CLI subprocess,
  so Claude Code's own deferral is off; the only deferral in play is Hermes's.

## (b) Plain chat-completions route
- agent/chat_completion_helpers.py `_build_chat_completions_kwargs` (l.1437) passes `tools_for_api`
  (= agent.tools, the same assembled list); agent/transports/chat_completions.py (≈ l.407) sets
  `api_kwargs["tools"]`. Same bridge, same setting. Only an xAI-specific rename of `tool_search`
  to `hermes_tool_search` differs (agent/chat_completion_helpers.py l.1344).

## Quoted source (≤10 lines)
tools/tool_search.py, should_activate:
    if config.enabled == "off":
        return False
    if deferrable_tokens > 0:
        return True
    return connections_granted

## Confirmed by the live log
agent.log (the runs of M3): "tool_search activated (tier 1): 4 core/visible tools kept,
132 deferred (~30711 tokens), listing full (budget ~4000 tokens)". So full MCP schemas were NOT sent;
a ≈4000-token-capped listing plus the bridge was.
