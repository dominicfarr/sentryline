"""Cross-Camera Object Tracking Tab. Read-only. See
docs/c4/level-3-operator-dashboard.md.
"""

from __future__ import annotations

from ..domain import ConfirmedMatch, TrackedObject
from ..event_log import EventLog
from .clip_player import ClipPlayer


class CrossCameraObjectTrackingTab:
    """Reads Tracked Objects (both cameras) and Confirmed Matches from the
    Event Log. See GLOSSARY.md: Cross-Camera Object Tracking Tab.
    """

    def __init__(self, event_log: EventLog, clip_player: ClipPlayer):
        self._event_log = event_log
        self._clip_player = clip_player

    def tracked_objects(self) -> list[TrackedObject]:
        return self._event_log.read_tracked_objects()

    def confirmed_matches(self) -> list[ConfirmedMatch]:
        return self._event_log.read_confirmed_matches()
