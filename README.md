# Joinedcontext Open Data connector

The Claude and ChatGPT/Codex plugin for the joinedcontext open-data MCP server. The plugin itself, with its usage notes, example prompts and tool list, lives in [plugin/](plugin/README.md).

| Path | What it is |
|---|---|
| `plugin/` | the plugin: manifests for Claude and Codex, `.mcp.json`, the `open-data` skill. Submit this folder. `assets/` holds the icon, outside the plugin. |
| `.claude-plugin/marketplace.json` | makes this repository a Claude Code marketplace that lists `plugin/` |
| `check.py`, `.github/workflows/check.yml` | directory rules tested against the live server |
| `SUBMISSION.md`, `PUBLISHING.md` | submission answers and manual; the ChatGPT review cases live in `plugin/.codex-plugin/plugin.json` |

The plugin directory accepts scripts only from Verified organizations, so `check.py` stays outside the plugin folder.

Install in Claude Code:

```bash
/plugin marketplace add joinedcontext/joinedcontext-connector
/plugin install joinedcontext-open-data@joinedcontext
```

## Check

`check.py` runs the directory's requirements against the live server: no-token `initialize`, a title and a read-only or destructive hint on every tool, tool names of 64 characters or fewer, the example prompts' tool calls, and the documentation, privacy, terms and support pages. It uses the Python standard library only.

```bash
python3 check.py                                            # production
python3 check.py https://api.dev.joinedcontext.com/api/mcp  # dev
```

The GitHub workflow runs it on every push and once a day.

## Submit

[PUBLISHING.md](PUBLISHING.md) is the step-by-step manual for Claude and ChatGPT. [SUBMISSION.md](SUBMISSION.md) holds every answer the developer portal at <https://claude.ai/directory/manage> asks for.
