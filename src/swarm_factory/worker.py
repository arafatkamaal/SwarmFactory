from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Protocol

from .models import SwarmTask


class SwarmWorker(Protocol):
    async def execute(self, task: SwarmTask, worktree_path: Path) -> tuple[bool, str]: ...


class MockWorker:
    """Deterministic worker for dry-runs and automated tests."""

    async def execute(self, task: SwarmTask, worktree_path: Path) -> tuple[bool, str]:
        await asyncio.sleep(0)
        return True, f"[mock:{task.assignee}] completed {task.id} in {worktree_path.name}"


class SubprocessWorker:
    """Invokes a headless coding CLI (e.g. claude, codex, gemini, opencode) inside the worker's worktree."""

    def __init__(self, binary: str = "claude") -> None:
        self.binary = binary

    async def execute(self, task: SwarmTask, worktree_path: Path) -> tuple[bool, str]:
        prompt = f"Task {task.id}: {task.title}\n\n{task.description}".strip()
        args = ["-p", prompt] if self.binary in ("claude", "gemini") else ["exec", prompt]
        proc = await asyncio.create_subprocess_exec(
            self.binary,
            *args,
            cwd=worktree_path,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await proc.communicate()
        output = (stdout or stderr).decode("utf-8", errors="replace").strip()
        return proc.returncode == 0, output
