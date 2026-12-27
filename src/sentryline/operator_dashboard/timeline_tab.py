"""Incident Timeline Reconstruction Tab. Read-only. See
docs/c4/level-3-operator-dashboard.md.
"""

from __future__ import annotations

from typing import Any

from ..event_log import EventLog
from .clip_player import ClipPlayer


class IncidentTimelineReconstructionTab:
    """Reads the events before and after a Flagged Incident from the Event
    Log. See GLOSSARY.md: Incident Timeline Reconstruction Tab.
    """

    def __init__(self, event_log: EventLog, clip_player: ClipPlayer):
        self._event_log = event_log
        self._clip_player = clip_player

    def timeline(self, incident_id: str) -> list[Any]:
        """Events before and after the incident. Return type left loose at
        skeleton stage — a real design would need its own small
        TimelineEvent type; out of scope for this discussion skeleton.

        Placeholder: consults the Event Log for the incident but doesn't
        yet reconstruct any entries — the timeline-entry shape isn't
        designed yet (see the implementation plan's Review Focus).
        """
        self._event_log.read_flagged_incident(incident_id)
        return []
