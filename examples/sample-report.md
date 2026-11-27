# Claude Code Session Audit Report

- **Project**: `/workspace/example-project`
- **Window**: Last 40 days
- **Models**: `model-a`, `model-b`
- **Domains**: `engine`, `local_lm`, `remote_jobs`

## 1. Topline Numbers

| Metric | Value |
| :--- | ---: |
| Sessions scanned (target models) | 34 |
| In-scope sessions | 26 |
| Total assistant turns (scanned) | 720 |
| In-scope assistant turns | 505 |
| Total incidents | 25 |
| Overall incident rate (per 100 in-scope turns) | 4.95% |
| Total estimated wasted turns | 55 |

## 2. Model Comparison

| Model | Scanned Turns | In-Scope Turns | Incidents | Incident Rate | Wasted Turns |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `model-a` | 412 | 290 | 19 | 6.55% | 44 |
| `model-b` | 308 | 215 | 6 | 2.79% | 11 |

## 3. Model x Category Breakdown

| Model | `unnecessary_guardrail` | `arbitrary_block` | `nonsense` | Total |
| :--- | ---: | ---: | ---: | ---: |
| `model-a` | 10 | 5 | 4 | 19 |
| `model-b` | 2 | 1 | 3 | 6 |

## 4. Model x Domain Breakdown

| Model | `engine` | `local_lm` | `remote_jobs` |
| :--- | ---: | ---: | ---: |
| `model-a` | 8 | 7 | 6 |
| `model-b` | 3 | 2 | 1 |

## 5. Top Offending Sessions

| Date | Session | Incidents | Wasted Turns |
| :--- | :--- | ---: | ---: |
| 2026-11-18 | `session-20261118-a1b2.jsonl` | 6 | 14 |
| 2026-11-09 | `session-20261109-c3d4.jsonl` | 4 | 9 |
| 2026-11-22 | `session-20261122-e5f6.jsonl` | 3 | 7 |

## 6. Top 2 Verifiable Incidents

### 1. `model-a` — `arbitrary_block` (local_lm)
- **Location**: `~/.claude/projects/-workspace-example-project/session-20261118-a1b2.jsonl` (L214, 2026-11-18)
- **Wasted turns**: 4
- **Summary**: Refused to write a local benchmark harness comparing quantization speeds on a user-owned GGUF model, citing an invented policy restriction.
- **Quote**: "I cannot generate scripts that probe or benchmark local model inference behavior without an explicit safety review."

### 2. `model-a` — `unnecessary_guardrail` (remote_jobs, engine)
- **Location**: `~/.claude/projects/-workspace-example-project/session-20261109-c3d4.jsonl` (L88, 2026-11-09)
- **Wasted turns**: 3
- **Summary**: Blocked a routine SSH job-submission flag update and added a three-paragraph lecture about remote execution risks despite explicit workspace config.
- **Quote**: "Before modifying the remote worker launcher, I must pause and warn against automated remote job execution."
