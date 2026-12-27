"""In-memory fakes for the Operator Dashboard's two collaborators, the Event
Log and the Report Generator, plus the ClipPlayer the read-only tabs take.
"""

from dataclasses import replace
from datetime import datetime

import pytest

from sentryline.domain import (
    AutomatedEventReport,
    BoundingBox,
    ConfirmedMatch,
    DetectedCrop,
    FlaggedIncident,
    NarrativeStatus,
    ObjectClass,
    TrackedObject,
)


class FakeEventLog:
    """EventLog in memory. Every method call is recorded by name in `calls`.

    Reports are copied on the way in and out, so a change only counts as
    persisted if the code under test actually calls `write_report`. Test
    setup should seed the attributes directly to keep `calls` clean.
    """

    def __init__(self):
        self.calls: list[str] = []
        self.tracked_objects: list[TrackedObject] = []
        self.confirmed_matches: list[ConfirmedMatch] = []
        self.incidents: dict[str, FlaggedIncident] = {}
        self.reports: dict[str, AutomatedEventReport] = {}

    def write_tracked_object(self, tracked_object):
        self.calls.append("write_tracked_object")
        self.tracked_objects.append(tracked_object)

    def write_confirmed_match(self, match):
        self.calls.append("write_confirmed_match")
        self.confirmed_matches.append(match)

    def write_flagged_incident(self, incident):
        self.calls.append("write_flagged_incident")
        self.incidents[incident.incident_id] = incident

    def read_flagged_incident(self, incident_id):
        self.calls.append("read_flagged_incident")
        return self.incidents[incident_id]

    def read_tracked_objects(self, camera_id=None):
        self.calls.append("read_tracked_objects")
        return [t for t in self.tracked_objects if camera_id in (None, t.camera_id)]

    def read_confirmed_matches(self):
        self.calls.append("read_confirmed_matches")
        return list(self.confirmed_matches)

    def read_report(self, incident_id):
        self.calls.append("read_report")
        report = self.reports.get(incident_id)
        return None if report is None else replace(report)

    def write_report(self, report):
        self.calls.append("write_report")
        self.reports[report.incident_id] = replace(report)


class FakeReportGeneratorClient:
    """ReportGeneratorClient that records each request and returns a draft."""

    def __init__(self):
        self.requested: list[str] = []

    def generate_report(self, incident_id):
        self.requested.append(incident_id)
        return AutomatedEventReport(
            incident_id=incident_id,
            status=NarrativeStatus.DRAFTED,
            original_narrative="Freshly generated narrative.",
        )


class FakeClipPlayer:
    def __init__(self):
        self.played: list[tuple[str, float, float]] = []

    def play(self, camera_id, start_seconds, end_seconds):
        self.played.append((camera_id, start_seconds, end_seconds))


def _backpack(track_id, camera_id):
    crop = DetectedCrop(
        camera_id=camera_id,
        frame_index=10,
        bounding_box=BoundingBox(0, 0, 10, 10),
        image_path=f"crops/{track_id}.png",
    )
    return TrackedObject(track_id, camera_id, ObjectClass.BACKPACK, crop)


@pytest.fixture
def event_log():
    """An Event Log holding one Confirmed Match and one Flagged Incident,
    with no report yet."""
    log = FakeEventLog()
    bag_a = _backpack("a-1", "camera_a")
    bag_b = _backpack("b-1", "camera_b")
    log.tracked_objects = [bag_a, bag_b]
    log.confirmed_matches = [ConfirmedMatch(bag_a, bag_b, 0.91, 12.0)]
    log.incidents = {
        "incident-1": FlaggedIncident("incident-1", bag_a, datetime(2026, 1, 1, 12, 0))
    }
    return log


@pytest.fixture
def report_generator():
    return FakeReportGeneratorClient()


@pytest.fixture
def clip_player():
    return FakeClipPlayer()
