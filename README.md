# Joinedcontext Open Data connector

The Claude and ChatGPT/Codex plugin for the joinedcontext open-data MCP server. The plugin itself, with its example prompts and tool list, lives in [plugin/](plugin/README.md).

| Path | What it is |
|---|---|
| `plugin/` | the plugin: Claude manifest, `.mcp.json`, the `open-data` skill. Submit this folder. It holds no URL outside the manifest link fields and no install steps; those live here. |
| `codex/.codex-plugin/plugin.json` | the ChatGPT/Codex manifest with listing and review cases, added to the ChatGPT ZIP |
| `assets/icon.png` | the icon, outside the plugin |
| `.claude-plugin/marketplace.json` | makes this repository a Claude Code marketplace that lists `plugin/` |
| `check.py`, `test_check.py`, `.github/workflows/check.yml` | directory rules tested against the live server, and the test of that script against canned answers |
| `SUBMISSION.md`, `PUBLISHING.md` | submission answers and manual; the ChatGPT review cases live in `codex/.codex-plugin/plugin.json` |

The plugin directory accepts scripts only from Verified organizations, so `check.py` stays outside the plugin folder.

| | |
|---|---|
| Server URL | `https://api.smartcity.joinedcontext.com/api/mcp` |
| Transport | Streamable HTTP |
| Authentication | none: the connector serves open data only |
| Documentation | <https://opendata.smartcity.joinedcontext.com/en/connector> |
| Privacy policy | <https://opendata.smartcity.joinedcontext.com/en/privacy> |
| Terms of use | <https://opendata.smartcity.joinedcontext.com/en/terms> |
| Support | <https://opendata.smartcity.joinedcontext.com/en/support>, <hello@joinedcontext.com> |

## Add it to Claude

**For the whole organization (Team or Enterprise):** an Owner opens **Admin settings → Connectors → Add custom connector**, names it `Joinedcontext Open Data` and pastes the server URL. Every member then finds it under **Settings → Connectors** and turns it on. Nobody logs in.

**For yourself (Pro or Max):** **Settings → Connectors → Add custom connector**, the same name and URL.

**Claude Code, as a plugin (MCP server plus a usage skill):**

```bash
/plugin marketplace add joinedcontext/joinedcontext-connector
/plugin install joinedcontext-open-data@joinedcontext
```

**Claude Code, the server only:**

```bash
claude mcp add --transport http joinedcontext https://api.smartcity.joinedcontext.com/api/mcp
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
