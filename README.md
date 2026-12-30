# AERAG Plugin

[AERAG](https://aerag.ai) connects company knowledge, decisions and open tasks to your assistant. This repository packages the same four [AERAG Skills](https://github.com/Aerag-AI/aerag-skills) for supported clients. The assistant works with your own AERAG permissions.

**Review before enabling message hooks.** When active and connected, they send your prompt and the final reply to AERAG with a session ID and, in the OpenAI runtime, a turn ID. This happens even with saving turned off. This version omits the working directory. To avoid sending messages automatically, leave these hooks disabled or install [only the skills](https://github.com/Aerag-AI/aerag-skills) with a direct connection.

## Installation

| Client | Package | Automatic events |
| --- | --- | --- |
| ChatGPT | [OpenAI package](plugins/aerag) with MCP, four skills and setup | Depends on the runtime. In a regular chat, use the explicit workflow below. |
| Codex | [Marketplace](.agents/plugins/marketplace.json), package `aerag@aerag-ai` | On supported local installations, a session hint and two MCP tool hooks after review. |
| Claude Code | [Marketplace](.claude-plugin/marketplace.json), package `aerag@aerag` | Two MCP tool hooks on supported versions. |
| Other MCP clients | Streamable HTTP and [portable skills](https://github.com/Aerag-AI/aerag-skills) | Only the capabilities your client implements. |

### ChatGPT

If your workspace provides AERAG, select it in the current chat and sign in. For a manually installed local plugin in the desktop app, add the GitHub marketplace as described below, refresh the app, select **AERAG Plugin** from that source and start a new conversation. For a workspace package use the contents of [plugins/aerag](plugins/aerag) with `plugin.json` at the archive root. Availability depends on workspace policy. GitHub publication by itself does not list a plugin in the public directory.

First ask “Check AERAG access and tell me which hooks are active. Do not write anything.” If only tools and skills are available, save this instruction in your project if you want the workflow.

> For project work, consult AERAG for relevant decisions first. Use the current Agentboard for open work. When I authorize follow-ups, check for duplicates and add concrete tasks to board agent. Before finishing, report confirmed changes and any gaps. Never save a transcript or make changes on a read-only request.

This workflow uses tools during a response. It cannot observe messages outside that task or run after a chat closes. See [OpenAI packaging and hook availability](https://developers.openai.com/plugins/build/plugins) and [hook configuration](https://developers.openai.com/codex/hooks).

### Codex

```sh
codex plugin marketplace add Aerag-AI/aerag-plugin
codex plugin add aerag@aerag-ai
```

Sign in via the client. If the connection needs login, use `codex mcp login aerag`. Check the server with `codex mcp list`. Review the three entries under `/hooks` or Settings → Hooks. If you already have AERAG hooks in your profile, choose one source before enabling the other. Start a new session and run `$aerag:aerag-setup`. On this runtime the AERAG protocol uses the client value `codex`. The plugin does not change your personal configuration.

### Claude Code

```text
/plugin marketplace add Aerag-AI/aerag-plugin
/plugin install aerag@aerag
```

Review the [two message hooks](hooks/hooks.json) before enabling the plugin. Open `/mcp`, choose `plugin:aerag:aerag` and sign in. The plugin and marketplace identifiers are unchanged. Existing installations may still refer to the former repository `Aerag-AI/aerag-claude-plugin`. Use the new address for new installations.

### Other clients

Use `https://mcp.aerag.ai/mcp/code` with Streamable HTTP and the client’s OAuth sign-in if you need the coding tools. A client with a different set of tools may support only knowledge search. Do not copy hook configuration between clients. The server name and event payload are specific to each runtime.

## Data flow and controls

- The OpenAI `SessionStart` reminder is fixed text. It reads no files or prompts. It describes the board workflow. Automatic follow-ups require your approval or an existing project instruction, an eligible account and access to the board. A read-only task stays read-only.
- `UserPromptSubmit` sends the prompt for matching knowledge and `Stop` sends the final answer. The hooks call `capture_turn` on the signed-in MCP connection. No direct API key, custom network script, transcript path, working directory or tool output is included in the templates. Text you paste or your assistant quotes may still be sensitive.
- AERAG returns material your account can access. The assistant provider processes it as conversation context. Never include secrets. Check your organisation’s rules before enabling these functions.
- Under **Settings → AI chats** in AERAG, choose automatic saving, asking for each conversation or off. With the ask setting, the service can hold pending messages for up to 30 minutes while waiting for a decision. The assistant uses `capture_decide` only for an authentic pending request after your explicit answer. Disabling storage or automatic search alone does not stop transmission. Disable the hooks, disconnect or uninstall to stop sending. Check separately for manually installed hooks.
- Without hooks, the assistant can search with `search_memory`, retrieve earlier conversations where allowed, save a specific note with `remember` and manage authorized cards. Tool arguments are sent only when the corresponding tool runs. Agent orchestration requires separate authorization, delegation and Git worktrees. A client without these features can still show the work and priorities.

## Maintain the packages

Maintain source skills in [aerag-skills](https://github.com/Aerag-AI/aerag-skills). With both repositories checked out next to each other, run `python tools/sync_skills.py ../aerag-skills` and review the changed snapshot. Run `python -B -m unittest discover -s tests` for offline checks. The current snapshot is recorded in [skills.lock.json](skills.lock.json).

The original integration is covered by [MIT](LICENSE). The shared skills, OpenAI package and associated tests retain [Apache 2.0](LICENSE-APACHE). These licenses cover the files distributed here. The AERAG service has separate terms. [Privacy](https://aerag.ai/en/privacy/) · [Setup](https://aerag.ai/en/connect/) · [Support](mailto:support@aerag.ai) · [Report a security issue privately](mailto:security@aerag.ai)

## Deutsch

Für ChatGPT und Codex ist das Paket unter [plugins/aerag](plugins/aerag) vorgesehen. Für Claude Code bleibt die bisherige Plugin-Kennung erhalten. Beide verwenden dieselben vier Skills. Die Nachrichten-Hooks übertragen Eingaben und Schlussantworten auch bei ausgeschalteter Speicherung an AERAG. Prüfe vor dem Einschalten vorhandene persönliche Hooks. Ohne passende Laufzeit lassen sich Suche, Aufgaben und gezielte Notizen direkt im Chat nutzen. Eine automatische Aufzeichnung findet durch die Skills allein nicht statt.
