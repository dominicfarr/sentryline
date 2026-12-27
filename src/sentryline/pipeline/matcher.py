"""Matcher: CLIP similarity across cameras. See docs/c4/level-3-pipeline.md
and docs/adr/0001-clip-similarity-for-cross-camera-matching.md.
"""

from __future__ import annotations

from typing import Protocol

from ..domain import ConfirmedMatch, TrackedObject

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

    def match(self, tracked_objects: list[TrackedObject]) -> list[ConfirmedMatch]:
        raise NotImplementedError
