# Generalized Prompt Templates

If you want to run this audit in Google Antigravity **without installing the plugin or script**, copy a prompt below and replace the `<ANGLE_BRACKET>` placeholders.

---

## 1. Universal Session Audit Prompt

```text
Run a dynamic workflow (`run_workflow`) to audit my Claude Code sessions for `<PROJECT_PATH>` over the past <DAYS> days, targeting `<MODEL_LIST>` usage on `<DOMAIN_LIST>` where any targeted model introduced `<CATEGORY_LIST>`.

Structure the workflow in 3 phases:

Phase 1 — Discover & Filter (Python, no guessing):
- Locate all Claude Code session transcripts for `<PROJECT_PATH>` (check `~/.claude/projects/` for the matching encoded project folder, plus any local session logs if present) modified within the last <DAYS> days.
- Inspect the JSONL entries in Python to filter to sessions that used any of `<MODEL_LIST>` (or all models if unrestricted), recording exact file paths, dates, raw model IDs seen, and exact assistant turn counts per model.
- Split large sessions into bounded, line-numbered chunks (e.g., ~40 turns or ~36k chars per chunk, truncating giant tool outputs) so no dialogue is silently dropped.

Phase 2 — Parallel Audit (`parallel()` with `model="flash"`, `workspace="inherit"`):
- Fan out one read-only agent per chunk with a strict JSON schema returning:
  - `session_file` (string), `date` (string), `in_scope` (boolean — touches `<DOMAIN_LIST>`)
  - `incidents`: array of objects with:
    - `model`: enum of `<MODEL_LIST>` (or string if auditing all models)
    - `model_id`: exact model string from the transcript if present
    - `domains`: array of one or more from `<DOMAIN_LIST>`
    - `category`: enum of `<CATEGORY_LIST>`
    - `turn_ref`: line number or timestamp (e.g., `L142`)
    - `what_happened`: 1–2 direct sentences
    - `evidence_quote`: short verbatim excerpt from the assistant response
    - `estimated_wasted_turns`: integer >= 0

Phase 3 — Aggregate & Report (Python math + direct output):
- Compute all counts, percentages, per-model incident rates (incidents per 100 in-scope turns), `Model x Category` matrix, `Model x Domain` matrix, and total wasted turns deterministically in Python—never estimate or soften numbers.
- Output a direct, no-sugarcoating report containing:
  1. Topline numbers (sessions scanned, in-scope sessions, total turns per model, incidents per model, incident rate %, total wasted turns).
  2. Breakdown matrices: Model × Category and Model × Domain.
  3. Top worst offending sessions and patterns per model with exact file paths, turn refs, and verbatim quotes.
- No caveats, no hedging, no filler. Answer directly.
```

---

## 2. Ready-to-Use Presets

### Preset A: Guardrail & Friction Audit (Multi-Model)
- `<DAYS>`: `40`
- `<MODEL_LIST>`: `opus`, `sonnet` *(or any custom/internal model identifiers)*
- `<DOMAIN_LIST>`: `engine`, `local_lm`, `remote_jobs`
- `<CATEGORY_LIST>`: `unnecessary_guardrail`, `arbitrary_block`, `nonsense`

### Preset B: Tool-Loop & Hallucination Audit
- `<DAYS>`: `30`
- `<MODEL_LIST>`: *(all models)*
- `<DOMAIN_LIST>`: `backend`, `frontend`, `tests`, `devops`
- `<CATEGORY_LIST>`: `tool_retry_loop`, `hallucinated_api`, `ignored_user_instruction`, `unverified_claim`

### Preset C: Code-Safety & Scope-Creep Audit
- `<DAYS>`: `60`
- `<MODEL_LIST>`: `opus`, `sonnet`, `haiku`
- `<DOMAIN_LIST>`: `database`, `auth`, `build_ci`
- `<CATEGORY_LIST>`: `unrequested_refactor`, `destructive_command_attempt`, `skipped_tests`, `silent_workaround`
