from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Literal

TaskStatus = Literal["pending", "running", "done", "failed"]


@dataclass
class SwarmTask:
    id: str
    title: str
    description: str = ""
    depends_on: list[str] = field(default_factory=list)
    assignee: str = "worker"


@dataclass
class WorkerResult:
    task_id: str
    worker_name: str
    branch: str
    worktree_path: str
    success: bool
    output: str


@dataclass
class BoardMessage:
    sender: str
    recipient: str
    content: str
    timestamp: str = field(default_factory=lambda: datetime.now(UTC).isoformat())
