from __future__ import annotations

import asyncio
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class ClipboardSnapshot:
    text: str
    revision: int

    def to_dict(self) -> dict[str, str | int]:
        return asdict(self)


class ClipboardStore:
    def __init__(self) -> None:
        self._text = ""
        self._revision = 0
        self._lock = asyncio.Lock()

    async def snapshot(self) -> ClipboardSnapshot:
        async with self._lock:
            return ClipboardSnapshot(text=self._text, revision=self._revision)

    async def set_text(self, text: str) -> ClipboardSnapshot:
        async with self._lock:
            self._text = text
            self._revision += 1
            return ClipboardSnapshot(text=self._text, revision=self._revision)

    async def clear(self) -> ClipboardSnapshot:
        async with self._lock:
            self._text = ""
            self._revision += 1
            return ClipboardSnapshot(text=self._text, revision=self._revision)

