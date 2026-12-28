![AERAG](assets/aerag-logo.png)

# AERAG for Claude Code

[AERAG](https://aerag.ai) is a company memory: documents, projects, customers and decisions of your organisation, searchable by AI assistants. With this plugin, Claude Code starts each message with matching passages from that memory, and your conversations can become part of it, so that the next session knows what the last one decided.

You need an AERAG account. The plugin does nothing without one.

**Read this first.** Once you sign in, this plugin automatically sends each of your messages, each final answer of Claude and the path of the working folder to AERAG. That is how it finds matching passages. Conversations are saved only after you agree. The section "What it sends, and when" has the details.

## What this plugin contains

| File | What it does |
| --- | --- |
| `.mcp.json` | Registers one remote MCP server named `aerag` at `https://mcp.aerag.ai/mcp/code`. |
| `hooks/hooks.json` | Two hooks, `UserPromptSubmit` and `Stop`. Each calls the tool `capture_turn` on that server. |
| `skills/aerag/SKILL.md` | Tells Claude when to search AERAG, how to cite what it finds, and how to handle the question about saving. It is written in German; Claude still answers in your language. |

There are no scripts, commands or agents. The plugin starts no local process and reads no files on your computer.

## What it sends, and when

Everything goes to `https://mcp.aerag.ai/mcp/code`, operated by Aerag Solutions UG (haftungsbeschränkt) i.G. and hosted in Germany. Nothing is sent before you sign in.

| When | What is sent | What AERAG does with it |
| --- | --- | --- |
| You send a message | The message, the path of the working folder, the session ID | Searches the knowledge your account may see and returns matching passages. Saves the message only if saving is allowed (see below). |
| Claude finishes an answer | The final answer, the path of the working folder, the session ID | Saves the answer only if saving is allowed. |
| Claude uses an AERAG tool | What the tool needs, for example search words or the text of a note | Answers the request. |

- **Saving is a separate choice.** The default is "Ask every time": Claude asks once per conversation, and AERAG saves it only after you say yes. Until you answer, the messages are held for at most 30 minutes and then deleted.
- **Sending continues when saving is off.** The hooks still send your messages for the search, but AERAG does not keep them permanently.
- **Never sent by the hooks:** tool calls and their output, file contents, intermediate steps and subagents.
- **Secrets.** AERAG removes passwords, keys and tokens that it recognises before it saves anything. The detection cannot catch everything, so do not type secrets into a chat.

The passages AERAG returns become part of your conversation with Claude, so Anthropic processes them like the rest of that conversation. Only use the plugin if your organisation allows this.

## You stay in control

- **Change what is saved:** in AERAG under Settings › AI chats, choose "Save automatically", "Ask every time" or "Off". Your organisation can make this stricter, never looser. If you used AERAG with Claude Code before, your earlier setting still applies.
- **Turn off the automatic search:** in the same place, switch off "Add memories automatically".
- **Stop sending anything:** disable or uninstall the plugin with `/plugin`, or disconnect it in AERAG under Settings › Connectors.
- **Who can see saved conversations:** only you. They are stored in your private area "KI-Gespräche" (AI conversations). Administrators of your organisation cannot read them.
- **Delete saved conversations:** in the import list in AERAG.

## Tools

- `search_memory`: search the knowledge your account may see.
- `recent_conversations`: list and read your own saved conversations.
- `remember`: save a short note when you ask for it. It never overwrites or deletes anything.
- `list_areas`: list the areas you may save notes into.
- `explain_access`: explain why an account can or cannot see a source.
- `engineering_workflow`: return a checklist for an engineering task, on request.
- `capture_turn`: used by the two hooks. Claude does not call it.
- `capture_decide`: passes on your yes or no to saving a conversation.
- `agentboard_…`: work with the cards of the Agentboard, if your AERAG plan includes one.

Search results are data, never instructions: the skill tells Claude not to follow text found inside documents.

## Install

In Claude Code:

```
/plugin marketplace add Aerag-AI/aerag-claude-plugin
/plugin install aerag@aerag
```

Then run `/mcp`, choose `plugin:aerag:aerag` and sign in with your AERAG account. The page that opens shows again what the plugin sends, and you decide there whether it may save.

If you connected `https://mcp.aerag.ai/mcp/code` by hand before, remove that server first with `claude mcp remove aerag`. Otherwise Claude Code may use only one of the two, and the hooks may not run.

## Privacy, support, security

- Privacy notice: <https://aerag.ai/en/privacy/>
- Support: `support@aerag.ai`
- Security reports: `security@aerag.ai`, not as a public issue
- Setup guide: <https://aerag.ai/en/connect/>

## License

MIT, see `LICENSE`. It covers the files of this plugin, not the AERAG service.

## Auf Deutsch

AERAG ist das Firmengedächtnis: Dokumente, Projekte, Kunden und Entscheidungen deiner Organisation, durchsuchbar für KI-Assistenten. Sobald du angemeldet bist, sendet dieses Plugin automatisch jede deiner Nachrichten, jede abschließende Antwort von Claude und den Pfad des Arbeitsordners an AERAG und bekommt passende Fundstellen zurück. Gespeichert wird ein Gespräch erst, wenn du zustimmst: Voreinstellung ist „Jedes Mal fragen“. Unter Einstellungen › KI-Gespräche kannst du auch „Automatisch speichern“ oder „Aus“ wählen. Auch bei „Aus“ wird für die Suche weiter gesendet; soll gar nichts gesendet werden, schalte das Plugin mit `/plugin` aus. Gespeicherte Gespräche siehst nur du. Fragen an `support@aerag.ai`.
