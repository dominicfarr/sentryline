"""In-memory fakes and fixture builders for the Report Generator tests."""

from __future__ import annotations

from datetime import datetime

from sentryline.domain import (
    AutomatedEventReport,
    BoundingBox,
    ConfirmedMatch,
    DetectedCrop,
    FlaggedIncident,
    ObjectClass,
    TrackedObject,
)
from sentryline.report_generator.incident_fact_reader import IncidentFacts
from sentryline.report_generator.narrative_generator import NarrativeResult


class FakeEventLog:
    """EventLog Protocol backed by plain lists and dicts."""

    def __init__(self) -> None:
        self.tracked_objects: list[TrackedObject] = []
        self.confirmed_matches: list[ConfirmedMatch] = []
        self.incidents: dict[str, FlaggedIncident] = {}
        self.reports: dict[str, AutomatedEventReport] = {}

    def write_tracked_object(self, tracked_object: TrackedObject) -> None:
        self.tracked_objects.append(tracked_object)

    def write_confirmed_match(self, match: ConfirmedMatch) -> None:
        self.confirmed_matches.append(match)

    def write_flagged_incident(self, incident: FlaggedIncident) -> None:
        self.incidents[incident.incident_id] = incident

    def read_flagged_incident(self, incident_id: str) -> FlaggedIncident:
        return self.incidents[incident_id]

    def read_tracked_objects(self, camera_id: str | None = None) -> list[TrackedObject]:
        return [
            t
            for t in self.tracked_objects
            if camera_id is None or t.camera_id == camera_id
        ]

    def read_confirmed_matches(self) -> list[ConfirmedMatch]:
        return list(self.confirmed_matches)

    def read_report(self, incident_id: str) -> AutomatedEventReport | None:
        return self.reports.get(incident_id)

    def write_report(self, report: AutomatedEventReport) -> None:
        # Keyed by incident, so one report per incident. The confirmed-report
        # guard is left out on purpose so tests exercise Draft Writer's own.
        self.reports[report.incident_id] = report


class FakeFactReader:
    def __init__(self, facts: IncidentFacts, calls: list) -> None:
        self._facts = facts
        self._calls = calls

    def read(self, incident_id: str) -> IncidentFacts:
        self._calls.append(("read", incident_id))
        return self._facts


class FakeNarrativeGenerator:
    def __init__(self, result: NarrativeResult, calls: list) -> None:
        self._result = result
        self._calls = calls

    def generate(self, facts: IncidentFacts) -> NarrativeResult:
        self._calls.append(("generate", facts))
        return self._result


class FakeDraftWriter:
    def __init__(self, report: AutomatedEventReport, calls: list) -> None:
        self._report = report
        self._calls = calls

    def write(
        self, facts: IncidentFacts, narrative: NarrativeResult
    ) -> AutomatedEventReport:
        self._calls.append(("write", facts, narrative))
        return self._report


def make_crop(camera_id: str, frame_index: int) -> DetectedCrop:
    return DetectedCrop(
        camera_id=camera_id,
        frame_index=frame_index,
        bounding_box=BoundingBox(10.0, 10.0, 50.0, 60.0),
        image_path=f"crops/{camera_id}-{frame_index}.jpg",
    )


def make_backpack(track_id: str, camera_id: str) -> TrackedObject:
    return TrackedObject(
        track_id=track_id,
        camera_id=camera_id,
        object_class=ObjectClass.BACKPACK,
        representative_crop=make_crop(camera_id, 1),
    )


def make_incident(incident_id: str = "inc-1") -> FlaggedIncident:
    return FlaggedIncident(
        incident_id=incident_id,
        backpack_tracked_object=make_backpack("bp-a", "cam-a"),
        flagged_at=datetime(2026, 1, 15, 12, 0, 0),
    )


def make_facts(incident_id: str = "inc-1") -> IncidentFacts:
    incident = make_incident(incident_id)
    return IncidentFacts(
        incident=incident,
        backpack_tracked_objects=[incident.backpack_tracked_object],
        confirmed_match=None,
        before_crop=None,
        after_crop=None,
    )
