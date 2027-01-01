from __future__ import annotations

import asyncio
import subprocess
from pathlib import Path

import pytest

from swarm_factory.board import MessageBoard
from swarm_factory.coordinator import SwarmCoordinator
from swarm_factory.dag import build_waves
from swarm_factory.models import SwarmTask


def init_git_repo(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-b", "main"], cwd=path, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=path, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.name", "Test User"], cwd=path, check=True, capture_output=True)
    (path / "README.md").write_text("# Swarm Test\n", encoding="utf-8")
    subprocess.run(["git", "add", "."], cwd=path, check=True, capture_output=True)
    subprocess.run(["git", "commit", "-m", "init"], cwd=path, check=True, capture_output=True)
    return path


def test_build_waves_and_cycle_detection() -> None:
    tasks = [
        SwarmTask(id="db", title="DB"),
        SwarmTask(id="api", title="API", depends_on=["db"]),
        SwarmTask(id="ui", title="UI", depends_on=["db"]),
        SwarmTask(id="e2e", title="E2E", depends_on=["api", "ui"]),
    ]
    waves = build_waves(tasks)
    assert [[t.id for t in w] for w in waves] == [["db"], ["api", "ui"], ["e2e"]]

    with pytest.raises(ValueError, match="Cycle"):
        build_waves([
            SwarmTask(id="a", title="A", depends_on=["b"]),
            SwarmTask(id="b", title="B", depends_on=["a"]),
        ])


def test_message_board_persistence(tmp_path: Path) -> None:
    board_path = tmp_path / "board.jsonl"
    board = MessageBoard(board_path)
    board.post("coordinator", "coder", "Start GH-1")
    board.post("coder", "coordinator", "Done GH-1")

    reloaded = MessageBoard(board_path)
    assert len(reloaded.list()) == 2
    assert len(reloaded.list("coder")) == 1


def test_coordinator_runs_waves_in_isolated_worktrees(tmp_path: Path) -> None:
    repo = init_git_repo(tmp_path / "repo")
    coord = SwarmCoordinator(repo)
    tasks = [
        SwarmTask(id="spec", title="Write spec", assignee="architect"),
        SwarmTask(id="impl", title="Implement", depends_on=["spec"], assignee="coder"),
    ]

    result = asyncio.run(coord.run(tasks))
    assert result.all_succeeded is True
    assert result.waves == [["spec"], ["impl"]]
    assert Path(result.results["spec"].worktree_path).exists()
    assert Path(result.results["impl"].worktree_path).exists()
