# SwarmFactory

Multi-agent coding & task swarm framework in Python (`uv`), bootstrapped with [FactoryFactory](https://github.com/arafatkamaal/FactoryFactory).

## Features

- **DAG Wave Scheduler** (`swarm_factory.dag`): Executes independent tasks in parallel topological waves and rejects dependency cycles.
- **Isolated Git Worktrees** (`swarm_factory.worktree`): Assigns each worker its own `git worktree` and branch (`swarm/<task-id>`).
- **Shared Message Board** (`swarm_factory.board`): Append-only JSONL board with `@mention` routing between coordinator and workers.
- **Pluggable Workers** (`swarm_factory.worker`): `MockWorker` for deterministic tests and `SubprocessWorker` for headless coding CLIs (`claude`, `codex`, `gemini`, `opencode`).

## Quickstart

```bash
uv sync
uv run pytest
uv run swarm run --repo . --goal "Bootstrap auth & API"
```
