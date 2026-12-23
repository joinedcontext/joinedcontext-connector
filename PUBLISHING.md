# Publishing manual

One repository holds everything for both stores. The plugin is the `plugin/` folder; the check script and submission notes stay outside it, because the Claude plugin directory accepts scripts only from Verified organizations.

| File | Claude | ChatGPT / Codex |
|---|---|---|
| `plugin/.mcp.json` | the MCP server, used by the plugin | the MCP server, used by the plugin |
| `plugin/.claude-plugin/plugin.json` | plugin manifest | |
| `.claude-plugin/marketplace.json` | makes this repo a plugin marketplace that lists `plugin/` | |
| `codex/.codex-plugin/plugin.json` | | plugin manifest, kept out of `plugin/` because it names `.mcp.json`, which the Claude directory policy refuses, with the store listing (`interface`), the 5 positive and 3 negative review cases and the Slovak listing text (`extensions.com.openai`) |
| `plugin/skills/open-data/SKILL.md` | how to use the tools well | the same skill |
| `assets/icon.png` | logo uploaded in the portal (512 × 512 PNG); kept out of `plugin/` because the directory policy refuses images the plugin does not need | logo and composer icon, added to the ZIP |
| `SUBMISSION.md` | answers for the Claude directory portal | |
| `check.py` | the directory rules, tested against the live server | the same |

## 0. Before any submission

1. T-4732 is on prod: every tool has a title and all three hints.
2. `python3 check.py` prints `all checks passed`.
3. `claude plugin validate plugin` prints `Validation passed`.
4. `plugin/` holds only Markdown, JSON and `LICENSE`: no image, no `.py`, no `#!` file, no package-manager file.
5. No file in `plugin/` holds a URL, domain, email address, install or shell command, package-manager name, `$VARIABLE`, settings-file name (`.mcp.json`) or the words settings, credentials, hooks, agents. URLs may stay only in the link fields of `plugin.json` (`homepage`, `author.url`, the four listing URLs) and in `url` of `.mcp.json`. Install steps and links live in the root `README.md`. CI enforces this (v1.0.3 was refused for it on 2026-12-09).

## 1. GitHub

The repository is public at `github.com/joinedcontext/joinedcontext-connector`. The `check` workflow runs the repository's own checks on every push, and `check.py` against the live server once a day and on demand, so a broken server shows as a red badge before a reviewer finds it.

## 2. Claude

### 2.1 Everyone in our organization, today

**Admin settings → Connectors → Add custom connector**: name `Joinedcontext Open Data`, URL `https://api.smartcity.joinedcontext.com/api/mcp`. Members turn it on under **Settings → Connectors**. Nobody logs in.

### 2.2 Claude Code users, today

```bash
/plugin marketplace add joinedcontext/joinedcontext-connector
/plugin install joinedcontext-open-data@joinedcontext
```

The plugin brings the MCP server and the `open-data` skill. To make it the default for a repository, commit this to that repository's `.claude/settings.json`:

```json
{
  "extraKnownMarketplaces": {
    "joinedcontext": { "source": { "source": "github", "repo": "joinedcontext/joinedcontext-connector" } }
  },
  "enabledPlugins": { "joinedcontext-open-data@joinedcontext": true }
}
```

### 2.3 The public Connectors Directory

1. Open <https://claude.ai/directory/manage>, then **Submit new → MCP connector**. Any paid plan can submit.
2. Paste the answers from `SUBMISSION.md` step by step and upload the logo from `assets`.
3. Submit. Anthropic scans the server and lists it as a Community connector. Status and reviewer feedback appear in the same portal; escalations go to <mcp-review@anthropic.com>.

### 2.4 The plugin directory

In the same portal choose **Submit new → Plugin bundle**:

1. **Source**: repository `joinedcontext/joinedcontext-connector`, plugin path `plugin`, branch empty (follows `main`). Every push to `main` becomes a new version and runs the checks again. Select **Validate** and fix anything marked **Blocking**, then **Re-validate**.
2. **Listing details**: the portal reads name and the four URLs from `.claude-plugin/plugin.json`; upload the icon from `assets/icon.png` there; the README becomes the description.
3. **Data handling**: our own API, open data only, no personal health data, no sponsored content.
4. **Compliance**: accept the acknowledgments.
5. **Review and submit**.

The connector listing (2.3) and the plugin can be paired there.

## 3. ChatGPT and Codex

OpenAI's Plugins Directory serves ChatGPT and Codex from one submission.

### 3.1 Account

1. In <https://platform.openai.com/settings/organization/general>, finish **business verification** for joinedcontext. Submission is blocked without it.
2. Only an organization Owner, or a member with **Apps Management Write**, can submit.

### 3.2 Domain verification

1. In <https://platform.openai.com/plugins>, open the draft and its **MCPs** tab. **Connect** shows a challenge token.
2. Give the token to the supervisor (it is public, not a secret). The deployer serves it as plain text at `https://api.smartcity.joinedcontext.com/.well-known/openai-apps-challenge`, with only the token in the body.
3. Check: `curl -s https://api.smartcity.joinedcontext.com/.well-known/openai-apps-challenge` prints exactly the token.

### 3.3 Package

```bash
v=1.0.4
git archive --format=zip -o joinedcontext-open-data-$v.zip HEAD:plugin .mcp.json skills README.md LICENSE
python3 -c "import sys, zipfile; z = zipfile.ZipFile(sys.argv[1], 'a'); z.write('codex/.codex-plugin/plugin.json', '.codex-plugin/plugin.json'); z.write('assets/icon.png')" joinedcontext-open-data-$v.zip
```

`HEAD:plugin` puts the plugin folder's contents at the ZIP root; the path list leaves the Claude manifest out. The second line adds the Codex manifest as `.codex-plugin/plugin.json` and the icon as `assets/icon.png`, where the manifest expects it. Raise `version` in `plugin/.claude-plugin/plugin.json` and `codex/.codex-plugin/plugin.json` before each new upload.

### 3.4 Submit

1. <https://platform.openai.com/plugins> → **Upload new or existing plugin**, choose the **developer identity** `joinedcontext`, upload the ZIP.
2. **Metadata & Skills**: fix any issue it lists, upload again.
3. **MCPs** → **Connect**: URL `https://api.smartcity.joinedcontext.com/api/mcp`, authentication **none**, complete the domain check, wait for the tool scan.
4. **Review information → Review details**: the 5 positive and 3 negative cases arrive with the ZIP (`extensions.com.openai.review.test_cases`) and are read-only there. Reviewer credentials: none needed. Add the demo video URL (a 1–2 minute screen recording of the three `defaultPrompt` questions in ChatGPT with the app on, link readable by anyone).
5. **Submit for review** and accept the attestations. Feedback arrives by email.
6. After approval: open the approved version and **Publish plugin**.

### 3.5 Before the listing, for our own workspace

A ChatGPT Business or Enterprise admin can add the server as a custom app (MCP URL above, no authentication) in the workspace settings, and members turn it on. On a personal plan, developer mode allows the same for one account.

## 4. After publishing

- Change a tool: run `check.py` against dev, then prod, then use **Rescan** in OpenAI's portal and **Sync** in Claude's.
- Change the listing text: edit `SUBMISSION.md` or `codex/.codex-plugin/plugin.json`, raise the version, and resubmit.
