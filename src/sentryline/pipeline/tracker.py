"""Tracker: wraps ByteTrack, per camera. See docs/c4/level-3-pipeline.md."""

from __future__ import annotations

from typing import Protocol

from ..domain import BoundingBox, DetectedCrop, ObjectClass, TrackedObject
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
    """Concrete adapter wrapping ByteTrack.

    Placeholder: real ByteTrack matches detections across frames by IoU and
    a Kalman-filter motion model. This stand-in instead keys each track on
    `(camera_id, object_class, bounding_box)`: an exact repeat of a box seen
    before on the same camera reuses its track id, anything else mints a new
    one. Real matching is deferred to the e2e/integration plan, alongside
    the Detector.

    The representative crop's `frame_index` is a placeholder `0`, and its
    `image_path` is a placeholder derived from camera and track id. Both stay
    until Footage Source passes real frames through (Review Focus, item 2).
    """

    def __init__(self) -> None:
        self._tracks: dict[tuple[str, ObjectClass, BoundingBox], str] = {}
        self._next_id = 0

    def track(self, camera_id: str, detections: list[Detection]) -> list[TrackedObject]:
        tracked: list[TrackedObject] = []
        for detection in detections:
            key = (camera_id, detection.object_class, detection.bounding_box)
            track_id = self._tracks.get(key)
            if track_id is None:
                self._next_id += 1
                track_id = f"{camera_id}-{self._next_id}"
                self._tracks[key] = track_id

            crop = DetectedCrop(
                camera_id=camera_id,
                frame_index=0,  # placeholder until real frames flow through
                bounding_box=detection.bounding_box,
                image_path=f"crops/{camera_id}/{track_id}.jpg",  # placeholder
            )
            tracked.append(
                TrackedObject(
                    track_id=track_id,
                    camera_id=camera_id,
                    object_class=detection.object_class,
                    representative_crop=crop,
                )
            )
        return tracked
