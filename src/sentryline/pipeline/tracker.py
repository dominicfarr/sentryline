"""Tracker: wraps ByteTrack, per camera. See docs/c4/level-3-pipeline.md."""

from __future__ import annotations

from typing import Protocol

from ..domain import TrackedObject
from .detector import Detection


class Tracker(Protocol):
    """Turns one camera's stream of detections into Tracked Objects, each
    carrying a representative Detected Crop. Tracks both `person` and
    `backpack` — only `backpack` Tracked Objects are persisted or matched
    downstream. See GLOSSARY.md: Tracker.
    """

    def track(
        self, camera_id: str, detections: list[Detection]
    ) -> list[TrackedObject]: ...


class ByteTracker:
    """Concrete adapter wrapping ByteTrack."""

    def track(self, camera_id: str, detections: list[Detection]) -> list[TrackedObject]:
        raise NotImplementedError
