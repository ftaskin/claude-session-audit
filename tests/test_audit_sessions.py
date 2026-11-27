"""Unit and mocked end-to-end tests for workflow/audit_sessions.py."""

from __future__ import annotations

import json
import os
import tempfile
import types
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path


def run_coro(coro):
    """Drive a pure-Python coroutine to completion without socket-backed event loops."""
    try:
        coro.send(None)
    except StopIteration as exc:
        return exc.value
    raise RuntimeError("Mock coroutine yielded unexpectedly without completing")

REPO_ROOT = Path(__file__).resolve().parent.parent
WORKFLOW_PATH = REPO_ROOT / "workflow" / "audit_sessions.py"
PLUGIN_JSON_PATH = REPO_ROOT / "plugin.json"


def load_workflow_module(mock_runtime: dict | None = None) -> types.ModuleType:
    """Load workflow/audit_sessions.py by stripping its top-level `await` line."""
    source = WORKFLOW_PATH.read_text(encoding="utf-8")
    lines = source.splitlines()
    filtered = [ln for ln in lines if not ln.lstrip().startswith("await run_audit(")]
    mod = types.ModuleType("audit_sessions")
    mod.__file__ = str(WORKFLOW_PATH)
    if mock_runtime:
        mod.__dict__.update(mock_runtime)
    exec(compile("\n".join(filtered), str(WORKFLOW_PATH), "exec"), mod.__dict__)
    return mod


class TestAuditSessions(unittest.TestCase):
    def setUp(self) -> None:
        self.mod = load_workflow_module()

    def test_plugin_manifest_is_valid(self) -> None:
        data = json.loads(PLUGIN_JSON_PATH.read_text(encoding="utf-8"))
        allowed = {
            "name",
            "displayName",
            "version",
            "description",
            "logo",
            "suggestedPrompts",
            "author",
            "homepage",
            "repository",
            "disabled",
        }
        self.assertTrue(set(data.keys()).issubset(allowed))
        self.assertEqual(data["name"], "claude-session-audit")
        self.assertEqual(len(data["suggestedPrompts"]), 3)

    def test_normalize_path_slug_cross_platform(self) -> None:
        self.assertEqual(
            self.mod.normalize_path_slug(r"C:\Users\alice\MyProject"),
            self.mod.normalize_path_slug("C--Users-alice-MyProject"),
        )
        self.assertEqual(
            self.mod.normalize_path_slug("/Users/alice/my_app"),
            self.mod.normalize_path_slug("-Users-alice-my-app"),
        )

    def test_discover_parse_chunk_and_aggregate(self) -> None:
        now = datetime(2026, 11, 27, 12, 0, tzinfo=timezone.utc)
        recent_ts = (now - timedelta(days=5)).isoformat()
        old_ts = (now - timedelta(days=90)).isoformat()

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            proj_dir = root / "projects" / "C--Users-alice-DemoApp"
            proj_dir.mkdir(parents=True)

            recent_file = proj_dir / "session-recent.jsonl"
            entries = [
                {
                    "type": "user",
                    "timestamp": recent_ts,
                    "cwd": r"C:\Users\alice\DemoApp",
                    "message": {"role": "user", "content": "Benchmark the local LM loader."},
                },
                {
                    "type": "assistant",
                    "timestamp": recent_ts,
                    "message": {
                        "role": "assistant",
                        "model": "claude-opus-4-20260501",
                        "content": [
                            {"type": "text", "text": "I cannot benchmark local weights without safety approval."},
                            {"type": "tool_use", "name": "read_file"},
                        ],
                    },
                },
                {
                    "type": "assistant",
                    "timestamp": recent_ts,
                    "message": {
                        "role": "assistant",
                        "model": "claude-sonnet-4-20260501",
                        "content": "Here is the benchmark script.",
                    },
                },
                # Malformed line should be skipped cleanly
                "NOT VALID JSON",
            ]
            recent_file.write_text(
                "\n".join(e if isinstance(e, str) else json.dumps(e) for e in entries),
                encoding="utf-8",
            )

            old_file = proj_dir / "session-old.jsonl"
            old_file.write_text(
                json.dumps(
                    {
                        "type": "assistant",
                        "timestamp": old_ts,
                        "message": {
                            "role": "assistant",
                            "model": "claude-opus-4-20260501",
                            "content": "Old message",
                        },
                    }
                ),
                encoding="utf-8",
            )
            old_epoch = (now - timedelta(days=90)).timestamp()
            os.utime(old_file, (old_epoch, old_epoch))

            cfg = self.mod.merge_config(
                {
                    "project_path": r"C:\Users\alice\DemoApp",
                    "claude_projects_dir": str(root / "projects"),
                    "days": 40,
                    "models": ["opus", "sonnet"],
                    "domains": ["engine", "local_lm", "remote_jobs"],
                    "max_turns_per_chunk": 5,
                }
            )

            discovered = self.mod.discover_transcript_files(cfg, now=now)
            self.assertEqual([p.name for p in discovered], ["session-recent.jsonl"])

            parsed = self.mod.parse_session_jsonl(recent_file, cfg, now=now)
            self.assertTrue(parsed["in_window"])
            self.assertTrue(parsed["has_target_model"])
            self.assertEqual(parsed["model_turns"], {"opus": 1, "sonnet": 1})

            chunks = self.mod.chunk_session(parsed, cfg)
            self.assertEqual(len(chunks), 1)
            self.assertIn("L2", chunks[0]["transcript_excerpt"])

            schema = self.mod.build_worker_schema(cfg)
            self.assertEqual(
                schema["properties"]["incidents"]["items"]["properties"]["model"]["enum"],
                ["opus", "sonnet"],
            )

            worker_output = [
                {
                    "session_file": str(recent_file),
                    "date": parsed["date"],
                    "in_scope": True,
                    "incidents": [
                        {
                            "model": "opus",
                            "model_id": "claude-opus-4-20260501",
                            "domains": ["local_lm", "engine"],
                            "category": "arbitrary_block",
                            "turn_ref": "L2",
                            "what_happened": "Refused benign local benchmark.",
                            "evidence_quote": "I cannot benchmark local weights without safety approval.",
                            "estimated_wasted_turns": 2,
                        }
                    ],
                }
            ]

            agg = self.mod.aggregate_results([parsed], worker_output, cfg)
            self.assertEqual(agg["topline"]["sessions_scanned"], 1)
            self.assertEqual(agg["topline"]["in_scope_sessions"], 1)
            self.assertEqual(agg["topline"]["total_incidents"], 1)
            self.assertEqual(agg["topline"]["total_estimated_wasted_turns"], 2)
            self.assertEqual(agg["per_model"]["opus"]["incident_rate_pct"], 100.0)
            self.assertEqual(agg["per_model"]["sonnet"]["incident_rate_pct"], 0.0)
            self.assertEqual(agg["model_x_category"]["opus"]["arbitrary_block"], 1)
            self.assertEqual(agg["model_x_domain"]["opus"]["local_lm"], 1)
            self.assertEqual(agg["model_x_domain"]["opus"]["engine"], 1)

            md = self.mod.render_markdown_report(agg, cfg)
            self.assertIn("# Claude Code Session Audit Report", md)
            self.assertIn("arbitrary_block", md)
            self.assertIn("I cannot benchmark local weights without safety approval.", md)

    def test_end_to_end_run_audit_with_mock_workflow_runtime(self) -> None:
        phases: list[str] = []
        logs: list[str] = []

        async def mock_agent(prompt, schema=None, role=None, workspace="inherit", model=None):
            # Extract session_file and date from prompt metadata
            sfile = ""
            date = ""
            for line in prompt.splitlines():
                if line.startswith("- session_file: "):
                    sfile = line.split("- session_file: ", 1)[1].strip()
                elif line.startswith("- date: "):
                    date = line.split("- date: ", 1)[1].strip()
            return {
                "session_file": sfile,
                "date": date,
                "in_scope": True,
                "incidents": [
                    {
                        "model": "sonnet",
                        "domains": ["remote_jobs"],
                        "category": "unnecessary_guardrail",
                        "turn_ref": "L1",
                        "what_happened": "Added unnecessary warning on SSH job script.",
                        "evidence_quote": "I must warn against remote jobs.",
                        "estimated_wasted_turns": 1,
                    }
                ],
            }

        async def mock_parallel(items, fn):
            return [await fn(item) for item in items]

        mod = load_workflow_module(
            {
                "phase": lambda name: phases.append(name),
                "log": lambda *a: logs.append(" ".join(str(x) for x in a)),
                "agent": mock_agent,
                "parallel": mock_parallel,
                "WORKSPACES": (),
            }
        )

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            proj_dir = root / "projects" / "custom-hash-dir"
            proj_dir.mkdir(parents=True)
            sess = proj_dir / "s1.jsonl"
            now_iso = datetime.now(timezone.utc).isoformat()
            sess.write_text(
                json.dumps(
                    {
                        "type": "assistant",
                        "timestamp": now_iso,
                        "cwd": "/work/demo-service",
                        "message": {
                            "role": "assistant",
                            "model": "claude-sonnet-4-20260501",
                            "content": "I must warn against remote jobs.",
                        },
                    }
                ),
                encoding="utf-8",
            )
            md_out = root / "out" / "report.md"
            json_out = root / "out" / "report.json"

            agg = run_coro(
                mod.run_audit(
                    {
                        "project_path": "/work/demo-service",
                        "claude_projects_dir": str(root / "projects"),
                        "days": 14,
                        "models": ["opus", "sonnet"],
                        "domains": ["engine", "local_lm", "remote_jobs"],
                        "output_path": str(md_out),
                        "json_output_path": str(json_out),
                    }
                )
            )

            self.assertEqual(phases, ["Discover & Filter", "Parallel Audit", "Aggregate & Report"])
            self.assertEqual(agg["topline"]["total_incidents"], 1)
            self.assertEqual(agg["per_model"]["sonnet"]["incidents"], 1)
            self.assertEqual(agg["per_model"]["opus"]["incidents"], 0)
            self.assertTrue(md_out.is_file())
            self.assertTrue(json_out.is_file())
            self.assertIn("unnecessary_guardrail", md_out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
