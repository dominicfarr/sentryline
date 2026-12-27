"""Pipeline: batch process wiring Footage Source -> Detector -> Tracker ->
Matcher / Incident Detector -> Event Log. Runs once per demo — no live loop.
See docs/c4/level-2-container.md and docs/c4/level-3-pipeline.md.
"""

from __future__ import annotations

from ..domain import ObjectClass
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
        backpacks_by_camera: dict[str, list] = {}
        people_by_camera: dict[str, list] = {}

        for camera_id in camera_ids:
            tracked_objects = []
            for frame in self._footage_source.frames(camera_id):
                detections = self._detector.detect(frame)
                tracked_objects = self._tracker.track(camera_id, detections)

            backpacks = [
                t for t in tracked_objects if t.object_class is ObjectClass.BACKPACK
            ]
            people = [
                t for t in tracked_objects if t.object_class is ObjectClass.PERSON
            ]
            backpacks_by_camera[camera_id] = backpacks
            people_by_camera[camera_id] = people

            for backpack in backpacks:
                self._event_log.write_tracked_object(backpack)

        all_backpacks = [b for bs in backpacks_by_camera.values() for b in bs]
        for match in self._matcher.match(all_backpacks):
            self._event_log.write_confirmed_match(match)

        for camera_id, backpacks in backpacks_by_camera.items():
            people = people_by_camera[camera_id]
            for backpack in backpacks:
                incident = self._incident_detector.check(backpack, people)
                if incident is not None:
                    self._event_log.write_flagged_incident(incident)
