"""Domain model shared across Pipeline, Report Generator, and Operator
Dashboard. Field names and relationships follow GLOSSARY.md. See
docs/architecture.md and docs/c4/level-3-*.md for the approved design these
types stand in for.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum


class ObjectClass(StrEnum):
    """Pretrained YOLO classes this project tracks. See docs/architecture.md
    Scope section."""

    PERSON = "person"
    BACKPACK = "backpack"


@dataclass(frozen=True)
class BoundingBox:
    """Pixel-space box in one frame. `centroid` is what the Incident Detector
    compares against the Proximity Threshold — see
    docs/c4/level-3-pipeline.md Design decision (proximity metric).
    """

    x1: float
    y1: float
    x2: float
    y2: float

    @property
    def centroid(self) -> tuple[float, float]:
        return ((self.x1 + self.x2) / 2, (self.y1 + self.y2) / 2)


@dataclass(frozen=True)
class DetectedCrop:
    """The cropped region fed to CLIP for matching. See GLOSSARY.md: Detected
    Crop."""

    camera_id: str
    frame_index: int
    bounding_box: BoundingBox
    image_path: str  # discussion-only stand-in for real pixel data


@dataclass
class TrackedObject:
    """A single object followed across frames of one camera, given a
    persistent ID via ByteTrack. See GLOSSARY.md: Tracked Object.

    `person` Tracked Objects are never written to the Event Log — see
    docs/c4/level-3-pipeline.md's scope clarification. Only `backpack` ones
    reach EventLog.write_tracked_object.
    """

    track_id: str
    camera_id: str
    object_class: ObjectClass
    representative_crop: DetectedCrop


@dataclass
class ConfirmedMatch:
    """Two Tracked Objects in different cameras' footage, judged the same
    physical object. See GLOSSARY.md: Confirmed Match (CLIP similarity
    >= 0.85, time window <= 60s — see sentryline.pipeline.matcher).
    """

    tracked_object_a: TrackedObject
    tracked_object_b: TrackedObject
    similarity: float
    time_gap_seconds: float


@dataclass
class FlaggedIncident:
    """A backpack Tracked Object with no person within the Proximity
    Threshold for longer than the duration threshold. See GLOSSARY.md:
    Flagged Incident, Proximity Threshold.
    """

    incident_id: str
    backpack_tracked_object: TrackedObject
    flagged_at: datetime
    duration_threshold_seconds: float = 15.0


class NarrativeStatus(StrEnum):
    """See GLOSSARY.md: Generation Failed."""

    NOT_REQUESTED = "not_requested"
    DRAFTED = "drafted"
    GENERATION_FAILED = "generation_failed"


@dataclass
class AutomatedEventReport:
    """See GLOSSARY.md: Automated Event Report.

    Holds two narrative fields by design (design review closed 2026-12-26):
    `original_narrative` is the Ollama-drafted text, written only by Draft
    Writer and never touched by an edit; `confirmed_narrative` is the
    Operator's (possibly edited) text, written only by Operator Confirmation.
    Regeneration overwrites `original_narrative` and is unavailable once
    `confirmed_narrative` is set — see
    docs/c4/level-3-report-generator.md Design decisions.
    """

    incident_id: str
    status: NarrativeStatus
    original_narrative: str | None = None
    confirmed_narrative: str | None = None
    confirmed_at: datetime | None = None

    @property
    def is_confirmed(self) -> bool:
        return self.confirmed_narrative is not None
