from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass
class WorktreeHandle:
    worktree_path: Path
    branch: str


class WorktreePool:
    """Creates and reuses isolated git worktrees per swarm worker task."""

    def __init__(self, repo_path: Path, worktrees_dir: Path | None = None, base_branch: str = "main") -> None:
        self.repo_path = repo_path.resolve()
        self.worktrees_dir = (worktrees_dir or (self.repo_path / ".swarm" / "worktrees")).resolve()
        self.base_branch = base_branch

    def acquire(self, task_id: str) -> WorktreeHandle:
        safe_id = "".join(c if c.isalnum() or c in "-_" else "-" for c in task_id)
        branch = f"swarm/{safe_id}"
        wt_path = self.worktrees_dir / safe_id

        if wt_path.exists():
            return WorktreeHandle(worktree_path=wt_path, branch=branch)

        wt_path.parent.mkdir(parents=True, exist_ok=True)
        branch_exists = (
            subprocess.run(
                ["git", "rev-parse", "--verify", branch],
                cwd=self.repo_path,
                check=False,
                capture_output=True,
            ).returncode
            == 0
        )

        cmd = (
            ["git", "worktree", "add", str(wt_path), branch]
            if branch_exists
            else ["git", "worktree", "add", "-b", branch, str(wt_path), self.base_branch]
        )
        subprocess.run(cmd, cwd=self.repo_path, check=True, capture_output=True, text=True)
        return WorktreeHandle(worktree_path=wt_path, branch=branch)
