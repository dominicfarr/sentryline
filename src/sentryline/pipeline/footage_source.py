"""Footage Source seam. See docs/adr/0003-footage-source-seam.md and
docs/c4/level-3-pipeline.md.
"""

from __future__ import annotations

from collections.abc import Iterator
from typing import Protocol


class Frame(Protocol):
    """A single decoded frame. Left abstract here — adapters decide the
    concrete representation (e.g. a numpy array)."""


class FootageSource(Protocol):
    """Yields frames per camera. This PoC implements only
    RecordedClipAdapter behind this seam; a live-feed adapter would
    implement the same Protocol without changing anything else — that's the
    point of the seam (ADR 0003).
    """

    def frames(self, camera_id: str) -> Iterator[Frame]: ...


class RecordedClipAdapter:
    """Reads the two self-filmed clips. Concrete adapter behind
    FootageSource. See docs/adr/0003-footage-source-seam.md.
    """

    def __init__(self, clip_paths: dict[str, str]):
        self._clip_paths = clip_paths

    def frames(self, camera_id: str) -> Iterator[Frame]:
        raise NotImplementedError
