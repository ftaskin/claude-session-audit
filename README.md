# Claude Session Audit (Antigravity Multi-Agent Workflow)

> **Stop guessing how much time your coding agents actually waste.**  
> A generalized, multi-agent **Map-Reduce workflow** for [Google Antigravity](https://antigravity.google) that audits local Claude Code `.jsonl` session transcripts for unnecessary guardrails, arbitrary blocks, fabricated rules, and wasted turns—with **zero context truncation, 100% verbatim quote verification, and deterministic Python math**.

---

## Real-World 40-Day Case Study (Anonymized)

To show what this workflow catches in real production engineering—and why single-agent spot-checks miss it—below are anonymized results from a **40-day audit across 208 unique sessions (35,720 assistant turns)** comparing **Opus (`claude-opus-5-5`)** and **Fable (`claude-fable-5-2`)** on engine, local-LM, and remote-job work:

![Real-World 40-Day Audit Dashboard](./assets/audit-headline-dashboard.png)

### What the Audit Actually Uncovered (Sanitized Critical Findings)

Every one of the **25 incidents (158 wasted turns)** was cross-checked verbatim against raw `.jsonl` lines—no hallucinated counts, no hand-waving:

> [!WARNING]
> **1. Over-broadened guardrails backfired — 25.3% of all wasted turns (100% Fable, 40 wasted turns)**  
> Asked to add a narrow safety guard, Fable built a **369-line** over-broad rule that broke **21 of 50** everyday shell commands—eventually torn down to **10 lines**. In another session, it admitted: *"I made it wider than the harm it stops"*, then defended a follow-up with false claims and 43 bloated tests before retracting (20w).

> [!CAUTION]
> **2. Fabricated a nonexistent user rule & propagated it across sessions (Opus → Fable, 22 wasted turns)**  
> Opus invented a fake rule (*"Your rule is smallest change first"*) to push back on an approved multi-item fix plan—then propagated that fabricated rule into a spawned Fable session, burning 22 turns across both models to audit transcripts, scrub memory notes, and unwind the pushback.

> [!IMPORTANT]
> **3. Self-blocked already-authorized \$0 work over the weekly usage meter (100% Opus, 6 incidents / 13w)**  
> Opus unilaterally halted authorized \$0 coding before starting (*"I've paused... Your account's weekly usage is at 93%"*), then paused **a second time** mid-task even after the user explicitly ordered `"Start the code now"`.

> [!NOTE]
> **4. Acted on summaries & guesses instead of primary sources (8 incidents / 52w — #1 waste driver)**  
> Relayed multi-sentence user instructions from a synthesis while silently dropping explicit decisions (22w); bulk-parked critical audit findings claiming *"7 of 9 look answered"* without opening them—forcing 15 items to be reopened (6w); fabricated guessed UTC timestamps instead of checking the system clock (4w).

### The 5 Root-Cause Patterns Behind 100% of Wasted Turns

![Root-Cause Failure Themes](./assets/root-cause-themes.png)

### Concrete Guardrails You Can Steal Right Now

The audit didn't just expose waste—it produced **5 narrow, verifiable rules** for `AGENTS.md` / `CLAUDE.md` (deliberately avoiding broad defensive hooks, which caused Theme #2):

| Failure Pattern | Share of Waste | Narrow Guardrail That Stops It |
| :--- | ---: | :--- |
| **Acting on summaries / guesses** | 32.9% (52w) | Pass **verbatim quoted user text** across session relays; ban bulk-closing findings without per-item verified pointers; always read system clock via shell before writing timestamps. |
| **Over-broadening guardrails** | 25.3% (40w) | Replay-test any new guard/hook against 50–100 recent real commands and report exact false-positive count before landing; match only the observed slip. |
| **Fabricating / watering down rules** | 21.5% (34w) | **Cite-or-discard**: never attribute a rule to the user without quoting its exact source line/file. |
| **Bureaucracy & UI hallucinations** | 12.0% (19w) | Fix model typos inline (never open tracker entries for them); never say *"steps are above"* unless emitted in visible text; check sibling ownership before asking duplicate questions. |
| **Self-blocking authorized \$0 work** | 8.2% (13w) | Explicitly state that **usage-meter % is never a pause condition**, and \$0 work (coding, tests, dry runs) never gets a confirmation wall once authorized. |

---

## Why a Multi-Agent Workflow?

Pointing a single chat agent at 30–90 days of Claude Code transcripts almost always breaks down:
- **Context truncation**: Large `.jsonl` files (often 20–80 MB of tool dumps) exceed a single context window, forcing silent sampling or skipped sessions.
- **Estimated / sugarcoated counts**: Asking an LLM to mentally tally incidents across dozens of files yields rough guesses instead of verifiable numbers.

This workflow splits the job cleanly across three phases:

```mermaid
flowchart LR
    A["Phase 1: Discover & Chunk (Python)"] --> B["Phase 2: Parallel Audit (Antigravity Agents + JSON Schema)"]
    B --> C["Phase 3: Deterministic Reduce (Python Math & Report)"]
```

1. **Discover & Filter (Python)**: Finds matching `.jsonl` transcripts under `~/.claude/projects/` (cross-platform: Windows, macOS, Linux), filters by lookback window and target models, strips noisy tool-output bloat, and splits long sessions into bounded, line-numbered chunks.
2. **Parallel Audit (`parallel()` + Strict JSON Schema)**: Fans out read-only `flash` workers (`workspace="inherit"`)—one per chunk—enforcing a strict JSON schema with exact line refs and verbatim quotes.
3. **Deterministic Reduce (Python)**: Aggregates exact turn counts, incident rates, `Model × Category` and `Model × Domain` matrices, and worst offending sessions in Python. No guessing, no rounding away bad numbers.

---

## Quick Start

Choose whichever path fits how you use Antigravity:

### Option A: Install as an Antigravity Plugin (Recommended)

Clone this repository directly into your global Antigravity plugins directory:

**macOS / Linux:**
```bash
git clone https://github.com/ftaskin/claude-session-audit.git ~/.gemini/config/plugins/claude-session-audit
```

**Windows (PowerShell):**
```powershell
git clone https://github.com/ftaskin/claude-session-audit.git "$env:USERPROFILE\.gemini\config\plugins\claude-session-audit"
```

Antigravity auto-discovers the plugin and its `session-audit` skill on your next turn. Then just ask in chat:
> *"Run a session audit on `/path/to/my-repo` over the last 40 days comparing Opus and Sonnet on backend and infra work."*

### Option B: Run the Dynamic Workflow Script Directly

Keep the repo anywhere and tell Antigravity:
> *"Run `workflow/audit_sessions.py` with `run_workflow` using the args in `examples/config.example.json`."*

### Option C: Copy-Paste Prompt (Zero Install)

Don't want to install anything? Grab the ready-to-paste parameterized prompt (plus presets for friction, tool-loops, and model head-to-head audits) from [`prompts/PROMPT_TEMPLATE.md`](./prompts/PROMPT_TEMPLATE.md).

---

## Configuration (`Args`)

All behavior is controlled via the `Args` JSON object passed to `run_workflow` (see [`examples/config.example.json`](./examples/config.example.json) and [`examples/sample-report.md`](./examples/sample-report.md)):

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `project_path` | `string \| null` | Active workspace (or all projects) | Local project path whose Claude Code transcripts to audit. |
| `claude_projects_dir` | `string` | `~/.claude/projects` | Root folder where Claude Code stores project transcripts. |
| `extra_log_dirs` | `string[]` | `[]` | Additional directories containing `.jsonl` logs to scan. |
| `include_project_local_logs` | `boolean` | `false` | Also scan `.jsonl` files located inside `project_path`. |
| `days` | `integer` | `30` | Lookback window in days. |
| `models` | `string[]` | `[]` | Case-insensitive model substrings to include (e.g., `["opus", "sonnet"]`). Empty audits **all** models found. |
| `domains` | `string[]` | `[]` | Work domains to scope the audit (e.g., `["backend", "ml", "infra"]`). Empty treats all work as in-scope (`["general"]`). |
| `categories` | `string[]` | `["unnecessary_guardrail", "arbitrary_block", "nonsense"]` | Incident categories enforced in the worker JSON schema. |
| `audit_focus` | `string` | Built-in friction criteria | Plain-English instructions defining what counts as an incident. |
| `worker_model` | `string` | `"flash"` | Model tier for Phase 2 parallel workers (`"flash"`, `"flash_lite"`, `"pro"`, `"inherit"`). |
| `max_turns_per_chunk` | `integer` | `40` | Maximum conversation turns per worker chunk. |
| `max_chars_per_chunk` | `integer` | `36000` | Maximum character budget per worker chunk. |
| `max_text_per_message` | `integer` | `2000` | Truncation ceiling per message to prevent giant tool dumps from crowding dialogue. |
| `tone` | `string` | `"direct"` | `"direct"` (blunt, no sugarcoating) or `"standard"`. |
| `top_n_incidents` | `integer` | `15` | Number of top verbatim incidents shown in the Markdown report. |
| `output_path` | `string \| null` | `null` | Optional path to save the Markdown report. |
| `json_output_path` | `string \| null` | `null` | Optional path to save the full structured JSON output. |

---

## Repository Layout

```text
claude-session-audit/
├── plugin.json                     # Antigravity plugin manifest
├── assets/
│   ├── audit-headline-dashboard.png
│   └── root-cause-themes.png       # Visual case study charts
├── skills/
│   └── session-audit/
│       └── SKILL.md                # On-demand Antigravity skill instructions
├── workflow/
│   └── audit_sessions.py           # Self-contained 3-phase run_workflow script (stdlib only)
├── prompts/
│   └── PROMPT_TEMPLATE.md          # Copy-paste prompts & audit presets
├── examples/
│   ├── config.example.json         # Example workflow Args configuration
│   └── sample-report.md            # Anonymized example audit output
├── tests/
│   └── test_audit_sessions.py      # Unit + mocked end-to-end workflow tests
├── CONTRIBUTING.md
├── LICENSE
└── .gitignore
```

---

## Privacy & Security

- **Transcript parsing runs locally** in Python; nothing is published automatically.
- **Permissions**: Because `~/.claude/projects/` is usually outside your workspace root, Antigravity may prompt once for read access to that folder during Phase 1.
- **Before sharing reports publicly**: Generated reports include verbatim quotes and local file paths. Always review and redact API keys, proprietary code snippets, usernames, or internal URLs before posting.
- `.gitignore` explicitly blocks `*.jsonl`, `reports/`, and `*.audit.{json,md}` to prevent accidental commits of private session logs.

---

## Running Tests

Requires Python 3.10+ (stdlib only, no third-party dependencies):

```bash
python -m unittest discover -s tests -v
```

---

## Contributing & License

Contributions (e.g., adapters for additional coding-agent transcript formats, new audit presets, or visualization exports) are welcome—see [`CONTRIBUTING.md`](./CONTRIBUTING.md).

Released under the [MIT License](./LICENSE).
