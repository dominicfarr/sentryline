"""Matcher: CLIP similarity across cameras. See docs/c4/level-3-pipeline.md
and docs/adr/0001-clip-similarity-for-cross-camera-matching.md.
"""

from __future__ import annotations

from itertools import combinations
from typing import Protocol

from ..domain import ConfirmedMatch, ObjectClass, TrackedObject

SIMILARITY_THRESHOLD = 0.85  # GLOSSARY.md: Confirmed Match
TIME_WINDOW_SECONDS = 60.0  # GLOSSARY.md: Confirmed Match


class Matcher(Protocol):
    """Compares `backpack` Tracked Objects across the two cameras only.
    Never compares `person` Tracked Objects — see GLOSSARY.md: Matcher,
    Incident Detector.
    """

    def match(self, tracked_objects: list[TrackedObject]) -> list[ConfirmedMatch]: ...


class ClipMatcher:
    """Concrete adapter wrapping CLIP image embeddings, compared by cosine
    similarity. See docs/adr/0001-clip-similarity-for-cross-camera-matching.md
    for why CLIP rather than a trained re-identification model.
    """

    def __init__(self, fps: float = 30.0):
        """`fps` converts frame-index gaps into seconds for the time window.
        Default 30.0 is an assumption; pass the real camera frame rate.
        """
        self._fps = fps

    def match(self, tracked_objects: list[TrackedObject]) -> list[ConfirmedMatch]:
        """Return one Confirmed Match per unordered cross-camera pair of
        `backpack` objects that clears both the similarity threshold and the
        time window. Person objects are ignored.

        Placeholder: similarity is 1.0 when both crops share an image path,
        else 0.0, standing in for real CLIP cosine similarity (see ADR 0001).
        """
        backpacks = [
            t for t in tracked_objects if t.object_class == ObjectClass.BACKPACK
        ]
        matches: list[ConfirmedMatch] = []
        for a, b in combinations(backpacks, 2):
            if a.camera_id == b.camera_id:
                continue
            similarity = (
                1.0
                if a.representative_crop.image_path == b.representative_crop.image_path
                else 0.0
            )
            time_gap_seconds = (
                abs(
                    a.representative_crop.frame_index
                    - b.representative_crop.frame_index
                )
                / self._fps
            )
            if (
                similarity >= SIMILARITY_THRESHOLD
                and time_gap_seconds <= TIME_WINDOW_SECONDS
            ):
                matches.append(ConfirmedMatch(a, b, similarity, time_gap_seconds))
        return matches
