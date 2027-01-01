from __future__ import annotations

import asyncio
from dataclasses import dataclass
from pathlib import Path

from .board import MessageBoard
from .dag import build_waves
from .models import SwarmTask, WorkerResult
from .worker import MockWorker, SwarmWorker
from .worktree import WorktreePool


@dataclass
class SwarmRunResult:
    waves: list[list[str]]
    results: dict[str, WorkerResult]
    all_succeeded: bool


class SwarmCoordinator:
    """Coordinates parallel worker agents across topological DAG waves."""

    def __init__(
        self,
        repo_path: Path,
        worker: SwarmWorker | None = None,
        base_branch: str = "main",
    ) -> None:
        self.repo_path = repo_path.resolve()
        self.worker: SwarmWorker = worker or MockWorker()
        self.pool = WorktreePool(self.repo_path, base_branch=base_branch)
        self.board = MessageBoard(self.repo_path / ".swarm" / "board.jsonl")

    async def run(self, tasks: list[SwarmTask]) -> SwarmRunResult:
        waves = build_waves(tasks)
        results: dict[str, WorkerResult] = {}
        all_succeeded = True

        self.board.post("coordinator", "all", f"Starting swarm with {len(tasks)} tasks across {len(waves)} waves")

        for wave_idx, wave in enumerate(waves, start=1):
            self.board.post("coordinator", "all", f"Wave {wave_idx}: {[t.id for t in wave]}")

            async def run_one(task: SwarmTask) -> WorkerResult:
                handle = self.pool.acquire(task.id)
                self.board.post("coordinator", task.assignee, f"Assigned {task.id} on {handle.branch}")
                ok, output = await self.worker.execute(task, handle.worktree_path)
                self.board.post(task.assignee, "coordinator", f"{task.id} {'OK' if ok else 'FAIL'}: {output}")
                return WorkerResult(
                    task_id=task.id,
                    worker_name=task.assignee,
                    branch=handle.branch,
                    worktree_path=str(handle.worktree_path),
                    success=ok,
                    output=output,
                )

            wave_results = await asyncio.gather(*(run_one(t) for t in wave))
            for res in wave_results:
                results[res.task_id] = res
                if not res.success:
                    all_succeeded = False

            if not all_succeeded:
                break

        return SwarmRunResult(
            waves=[[t.id for t in w] for w in waves],
            results=results,
            all_succeeded=all_succeeded,
        )
