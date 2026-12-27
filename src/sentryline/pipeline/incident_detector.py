"""Incident Detector: the unattended-object rule. See
docs/c4/level-3-pipeline.md's Design decision closing this review (proximity
metric) and GLOSSARY.md: Proximity Threshold, Flagged Incident.
"""

from __future__ import annotations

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
    raise NotImplementedError
