---
name: session-audit
description: >-
  Run a multi-agent Map-Reduce audit over Claude Code JSONL session transcripts
  using Antigravity's `run_workflow` tool. Computes exact per-model incident
  rates, category/domain matrices, and verbatim quotes without context
  truncation or estimated numbers.
---

# Claude Code Session Audit Skill

Use this skill when the user wants to audit past Claude Code sessions for model
friction, unnecessary guardrails, arbitrary refusals/blocks, tool-loop waste, or
side-by-side model comparisons over a multi-day/multi-week history.

## How to Run

Execute the bundled dynamic workflow script via `run_workflow` using
`ScriptPath` pointing to `workflow/audit_sessions.py` (relative to this plugin's
root directory) and pass the user's parameters in `Args`.

### Supported `Args`

| Arg | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `project_path` | `string \| null` | Active workspace (or all projects) | Local repo path whose Claude Code sessions to audit. |
| `claude_projects_dir` | `string` | `~/.claude/projects` | Root directory where Claude Code stores project JSONL logs. |
| `extra_log_dirs` | `string[]` | `[]` | Additional directories containing `.jsonl` session logs. |
| `include_project_local_logs` | `boolean` | `false` | Also scan `.jsonl` files inside `project_path`. |
| `days` | `integer` | `30` | Lookback window in days. |
| `models` | `string[]` | `[]` | Case-insensitive model substrings to audit (e.g. `["opus", "sonnet"]`). Empty audits all models found. |
| `domains` | `string[]` | `[]` | Work domains to scope the audit (e.g. `["engine", "local_lm", "remote_jobs"]`). Empty marks all turns in scope. |
| `categories` | `string[]` | `["unnecessary_guardrail", "arbitrary_block", "nonsense"]` | Incident categories enforced in the worker JSON schema. |
| `audit_focus` | `string` | Built-in friction prompt | Plain-English instructions defining what counts as an incident. |
| `worker_model` | `string` | `"flash"` | Model tier for Phase 2 parallel workers (`"flash"`, `"flash_lite"`, `"pro"`, `"inherit"`). |
| `max_turns_per_chunk` | `integer` | `40` | Max conversation turns per parallel chunk. |
| `max_chars_per_chunk` | `integer` | `36000` | Max formatted characters per parallel chunk. |
| `tone` | `string` | `"direct"` | `"direct"` (blunt, no sugarcoating) or `"standard"`. |
| `output_path` | `string \| null` | `null` | Optional path to write the Markdown report. |
| `json_output_path` | `string \| null` | `null` | Optional path to write the raw aggregated JSON. |

## Execution Rules

1. **Confirm parameters briefly if ambiguous** (project path, lookback days,
   target models, target domains). If the user gave all parameters clearly, run
   immediately.
2. **Never fabricate or soften numbers.** Present the exact counts and rates
   returned by Phase 3 of `workflow/audit_sessions.py`.
3. **Permissions**: Because `~/.claude/projects` is usually outside the active
   workspace, tell the user upfront if Antigravity prompts for read access to
   that directory.
4. **Privacy**: Never push or share raw transcripts; remind the user to redact
   secrets or proprietary code snippets before publishing any generated report.
