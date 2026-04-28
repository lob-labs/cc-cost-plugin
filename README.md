# cc-cost-plugin

A Claude Code plugin that analyzes session transcripts and reports cost,
prompt-cache hit rate, tool-call distribution, and prioritized
cost-optimization recommendations.

This repo doubles as a Claude Code marketplace and a single plugin (`cc-cost`).

## Install

```
/plugin marketplace add lob-labs/cc-cost-plugin
/plugin install cc-cost@cc-cost-plugin
```

After install, restart Claude Code. The slash commands and SessionEnd hook
are wired automatically.

To uninstall:

```
/plugin uninstall cc-cost@cc-cost-plugin
/plugin marketplace remove cc-cost-plugin
```

## Requirements

- Python 3 on `PATH` (the bundled analyzer is a single-file `cc-cost.py`).
- Claude Code session transcripts under `~/.claude/projects/` (the default
  location). The analyzer also accepts an explicit `.jsonl` path.

## Commands

### `/cc-cost [args...]`

Runs the cc-cost analyzer with the arguments you pass. With no arguments it
scans every transcript under `~/.claude/projects/` and prints aggregate cost,
cache hit rate, and per-session totals.

Examples:

```
/cc-cost
/cc-cost --top 5
/cc-cost --project money
/cc-cost ~/.claude/projects/foo/session-abc.jsonl
```

### `/cc-diagnose [args...]`

Equivalent to `cc-cost --diagnose` and defaults to `--top 1` if you give no
args. Prints prioritized recommendations ranked by potential cost impact:

- Prompt cache hit rate (sub-30% means roughly 10x overspend on input tokens).
- Output verbosity (output is 5x input — cap it in the system prompt).
- Tool-call patterns (Bash-heavy sessions re-pay the prompt every call).
- Single-turn cost spikes from a giant tool result blowing up context.

Examples:

```
/cc-diagnose
/cc-diagnose --top 3
/cc-diagnose ~/.claude/projects/foo/session-abc.jsonl
```

## Hooks

### `SessionEnd`

When a Claude Code session ends, the plugin reads `transcript_path` from
the event payload and runs `cc-cost --diagnose` on just that transcript
(falling back to `--top 1 --diagnose` across all projects if the path is
missing). Output is emitted as a `systemMessage` envelope.

Caveat: a `SessionEnd` hook fires while the session is closing, so its
output may surface in logs or the next session start rather than live in
the chat. If you want a live view, run `/cc-diagnose` interactively.

To disable the hook without uninstalling the plugin, remove or rename
`hooks/hooks.json` in the installed plugin root.

## Layout

```
.claude-plugin/
  plugin.json          # plugin manifest (name, description, author)
  marketplace.json     # makes this repo addable as a marketplace
commands/
  cc-cost.md           # /cc-cost slash command
  cc-diagnose.md       # /cc-diagnose slash command
hooks/
  hooks.json           # registers the SessionEnd hook
  session_end.py       # hook implementation; reads stdin, runs analyzer
scripts/
  cc-cost.py           # bundled analyzer (single file, stdlib only)
README.md
LICENSE
```

The hook and slash commands locate the analyzer through
`${CLAUDE_PLUGIN_ROOT}/scripts/cc-cost.py`, which Claude Code populates with
the absolute path to the installed plugin.

## Pricing data

The analyzer's pricing table (`PRICES` in `scripts/cc-cost.py`) reflects
Claude family list prices observed at 2026-04. Update it when Anthropic
changes pricing.

## Notes / assumptions

The Claude Code plugin format is documented partially via
`anthropics/claude-plugins-official` and community plugins like
`rohitg00/pro-workflow`. This plugin follows the conventions visible there:

- A `.claude-plugin/plugin.json` manifest with `name`, `description`,
  `author`, optional `version`, `homepage`, `repository`, `license`, and
  `keywords`.
- A `.claude-plugin/marketplace.json` so the repo can be added as a
  marketplace via `/plugin marketplace add owner/repo`.
- Slash commands as Markdown files under `commands/` with YAML frontmatter
  (`description`, `argument-hint`, `allowed-tools`).
- Hooks as a `hooks/hooks.json` file mapping events
  (`PreToolUse`, `PostToolUse`, `Stop`, `SessionEnd`, `UserPromptSubmit`,
  etc.) to commands invoked with `${CLAUDE_PLUGIN_ROOT}` as the install
  root.

If your Claude Code version uses a slightly different shape (e.g. expects
plugin entry inside `marketplace.json` to omit `source: "./"`), adjust
`marketplace.json` accordingly — the rest of the layout is stable.

## License

MIT — see `LICENSE`.
