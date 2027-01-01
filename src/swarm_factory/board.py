from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from .models import BoardMessage


class MessageBoard:
    """Append-only JSONL message board for coordinator <-> worker communication."""

    def __init__(self, board_file: Path | None = None) -> None:
        self.board_file = board_file
        self._messages: list[BoardMessage] = []
        if self.board_file is not None:
            self.board_file.parent.mkdir(parents=True, exist_ok=True)
            if self.board_file.exists():
                for line in self.board_file.read_text(encoding="utf-8").splitlines():
                    if line.strip():
                        self._messages.append(BoardMessage(**json.loads(line)))

    def post(self, sender: str, recipient: str, content: str) -> BoardMessage:
        msg = BoardMessage(sender=sender, recipient=recipient, content=content)
        self._messages.append(msg)
        if self.board_file is not None:
            with self.board_file.open("a", encoding="utf-8") as f:
                f.write(json.dumps(asdict(msg)) + "\n")
        return msg

    def list(self, recipient: str | None = None) -> list[BoardMessage]:
        if recipient is None:
            return list(self._messages)
        return [m for m in self._messages if m.recipient in (recipient, "all")]
