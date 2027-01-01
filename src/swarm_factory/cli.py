from __future__ import annotations

import argparse
import asyncio
from pathlib import Path

from .board import MessageBoard
from .coordinator import SwarmCoordinator
from .models import SwarmTask


def main() -> None:
    parser = argparse.ArgumentParser(prog="swarm", description="SwarmFactory multi-agent orchestrator")
    sub = parser.add_subparsers(dest="command", required=True)

    run_p = sub.add_parser("run", help="Run a sample multi-agent swarm on a repository")
    run_p.add_argument("--repo", default=".", help="Target git repository")
    run_p.add_argument("--goal", default="Implement feature", help="Swarm goal")

    board_p = sub.add_parser("board", help="Print messages from the swarm board")
    board_p.add_argument("--repo", default=".", help="Target git repository")

    args = parser.parse_args()
    repo = Path(args.repo).resolve()

    if args.command == "run":
        tasks = [
            SwarmTask(id="spec", title=f"Spec: {args.goal}", assignee="architect"),
            SwarmTask(id="impl", title=f"Implement: {args.goal}", depends_on=["spec"], assignee="coder"),
            SwarmTask(id="verify", title=f"Verify: {args.goal}", depends_on=["impl"], assignee="qa"),
        ]
        coord = SwarmCoordinator(repo)
        res = asyncio.run(coord.run(tasks))
        print(f"Swarm finished: all_succeeded={res.all_succeeded} waves={res.waves}")
    elif args.command == "board":
        board = MessageBoard(repo / ".swarm" / "board.jsonl")
        for m in board.list():
            print(f"[{m.timestamp}] {m.sender} -> {m.recipient}: {m.content}")


if __name__ == "__main__":
    main()
