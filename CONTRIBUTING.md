# Contributing

Contributions are welcome! Ideas that fit well in this repo:

- **Transcript adapters**: Support for additional coding-agent session formats (e.g., Codex, Cursor, Gemini CLI, OpenCode) while keeping `workflow/audit_sessions.py` stdlib-only and self-contained.
- **Audit presets**: Reusable `categories` + `audit_focus` definitions in `prompts/PROMPT_TEMPLATE.md`.
- **Report renderers**: Additional export formats (CSV, HTML charts) derived deterministically from Phase 3 JSON output.

## Development Rules

1. **Keep `workflow/audit_sessions.py` self-contained (Python stdlib only).** Antigravity's `run_workflow` runtime executes the script directly and does not import local sibling modules.
2. **Never commit real session transcripts or personal reports.** Use synthetic fixtures in `tests/`.
3. **Run the test suite before opening a PR:**
   ```bash
   python -m unittest discover -s tests -v
   ```
