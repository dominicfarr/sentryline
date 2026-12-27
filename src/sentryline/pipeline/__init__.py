"""Pipeline: batch process wiring Footage Source -> Detector -> Tracker ->
Matcher / Incident Detector -> Event Log. Runs once per demo — no live loop.
See docs/c4/level-2-container.md and docs/c4/level-3-pipeline.md.
"""

from __future__ import annotations

from ..event_log import EventLog
from .detector import Detector
from .footage_source import FootageSource
from .incident_detector import IncidentDetector
from .matcher import Matcher
from .tracker import Tracker


class Pipeline:
    def __init__(
        self,
        footage_source: FootageSource,
        detector: Detector,
        tracker: Tracker,
        matcher: Matcher,
        incident_detector: IncidentDetector,
        event_log: EventLog,
    ):
        self._footage_source = footage_source
        self._detector = detector
        self._tracker = tracker
        self._matcher = matcher
        self._incident_detector = incident_detector
        self._event_log = event_log

    def run(self, camera_ids: list[str]) -> None:
        """One pass over all cameras' footage. Writes backpack Tracked
        Objects, Confirmed Matches, and Flagged Incidents to the Event Log.
        `person` Tracked Objects never reach the Event Log — see
        docs/c4/level-3-pipeline.md.
        """
        raise NotImplementedError
