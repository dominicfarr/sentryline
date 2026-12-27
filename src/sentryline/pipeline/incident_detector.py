"""Incident Detector: the unattended-object rule. See
docs/c4/level-3-pipeline.md's Design decision closing this review (proximity
metric) and GLOSSARY.md: Proximity Threshold, Flagged Incident.
"""

from __future__ import annotations

from datetime import datetime
from typing import Protocol

from ..domain import FlaggedIncident, TrackedObject

PROXIMITY_THRESHOLD_PIXELS = 150.0  # placeholder for discussion; tunable
# A centroid_distance() <= PROXIMITY_THRESHOLD_PIXELS counts as attending
# (inclusive at the boundary) — see GLOSSARY.md: Proximity Threshold.
DURATION_THRESHOLD_SECONDS = 15.0  # GLOSSARY.md: Flagged Incident, target


class IncidentDetector(Protocol):
    """Watches a backpack Tracked Object against any person Tracked Objects
    in the same camera. `person` Tracked Objects passed in exist only in
    memory for this call — never persisted, never identified, never matched
    across cameras. See GLOSSARY.md: Incident Detector.
    """

    def check(
        self,
        backpack: TrackedObject,
        people: list[TrackedObject],
    ) -> FlaggedIncident | None: ...


def centroid_distance(a: TrackedObject, b: TrackedObject) -> float:
    """Pixel centroid-to-centroid distance — the chosen Proximity Threshold
    metric (not a real-world distance; see docs/architecture.md's known
    limitation). See docs/c4/level-3-pipeline.md Design decisions.
    """
    ax, ay = a.representative_crop.bounding_box.centroid
    bx, by = b.representative_crop.bounding_box.centroid
    return ((ax - bx) ** 2 + (ay - by) ** 2) ** 0.5


class UnattendedBackpackDetector:
    """Concrete `IncidentDetector`: tracks, per backpack `track_id`, the
    frame-seconds at which its current unattended streak began. Absent from
    `_unattended_since` means currently attended (a person is within the
    Proximity Threshold). See GLOSSARY.md: Incident Detector, Flagged
    Incident, Proximity Threshold.
    """

    def __init__(
        self,
        proximity_threshold_pixels: float = PROXIMITY_THRESHOLD_PIXELS,
        duration_threshold_seconds: float = DURATION_THRESHOLD_SECONDS,
        fps: float = 30.0,
    ) -> None:
        self._proximity_threshold_pixels = proximity_threshold_pixels
        self._duration_threshold_seconds = duration_threshold_seconds
        self._fps = fps
        self._unattended_since: dict[str, float] = {}

    def check(
        self,
        backpack: TrackedObject,
        people: list[TrackedObject],
    ) -> FlaggedIncident | None:
        track_id = backpack.track_id
        frame_index = backpack.representative_crop.frame_index
        current_time = frame_index / self._fps

        attended = any(
            centroid_distance(backpack, person) <= self._proximity_threshold_pixels
            for person in people
        )

        if attended:
            self._unattended_since.pop(track_id, None)
            return None

        start_time = self._unattended_since.setdefault(track_id, current_time)
        elapsed = current_time - start_time

        if elapsed > self._duration_threshold_seconds:
            return FlaggedIncident(
                incident_id=f"{track_id}-{frame_index}",
                backpack_tracked_object=backpack,
                flagged_at=datetime.now(),
                duration_threshold_seconds=self._duration_threshold_seconds,
            )

        return None
