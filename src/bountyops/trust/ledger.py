from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


@dataclass
class ReplayEvent:
    seq: int
    event: str
    payload: dict[str, Any]
    prev_hash: str
    event_hash: str


class ReplayLedger:
    """Append-only hash-chained audit trail for judge-visible decision replay."""

    def __init__(self, path: str | Path | None = None):
        self.path = Path(path) if path else None
        self.events: list[ReplayEvent] = []
        if self.path and self.path.exists():
            self._load()

    @staticmethod
    def _digest(seq: int, event: str, payload: dict[str, Any], prev_hash: str) -> str:
        canonical = json.dumps(
            {"seq": seq, "event": event, "payload": payload, "prev_hash": prev_hash},
            sort_keys=True,
            separators=(",", ":"),
            default=str,
        )
        return "sha256:" + hashlib.sha256(canonical.encode()).hexdigest()

    def append(self, event: str, payload: dict[str, Any]) -> ReplayEvent:
        seq = len(self.events) + 1
        prev_hash = self.events[-1].event_hash if self.events else "GENESIS"
        item = ReplayEvent(
            seq=seq,
            event=event,
            payload=payload,
            prev_hash=prev_hash,
            event_hash=self._digest(seq, event, payload, prev_hash),
        )
        self.events.append(item)
        self._flush()
        return item

    def verify_chain(self) -> bool:
        prev = "GENESIS"
        for idx, item in enumerate(self.events, start=1):
            if item.seq != idx or item.prev_hash != prev:
                return False
            expected = self._digest(item.seq, item.event, item.payload, item.prev_hash)
            if expected != item.event_hash:
                return False
            prev = item.event_hash
        return True

    def replay(self) -> list[dict[str, Any]]:
        return [asdict(e) for e in self.events]

    def _flush(self) -> None:
        if not self.path:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            "\n".join(json.dumps(asdict(e), sort_keys=True) for e in self.events) + "\n"
        )

    def _load(self) -> None:
        self.events = [
            ReplayEvent(**json.loads(line))
            for line in self.path.read_text().splitlines()
            if line.strip()
        ]
