"""Behaviour spec: Pipeline.run. Red until the orchestration is implemented.

The fakes make the intended call graph concrete:
Footage Source -> Detector -> Tracker -> Matcher / Incident Detector -> Event Log.
"""

from datetime import datetime

import pytest

from sentryline.domain import (
    BoundingBox,
    ConfirmedMatch,
    FlaggedIncident,
    ObjectClass,
)
from sentryline.pipeline import Pipeline
from sentryline.pipeline.detector import Detection

CAMERAS = ["cam_a", "cam_b"]


class FakeEventLog:
    def __init__(self):
        self.tracked_objects = []
        self.confirmed_matches = []
        self.flagged_incidents = []
        self.reports = {}

    def write_tracked_object(self, tracked_object):
        self.tracked_objects.append(tracked_object)

    def write_confirmed_match(self, match):
        self.confirmed_matches.append(match)

    def write_flagged_incident(self, incident):
        self.flagged_incidents.append(incident)

    def read_flagged_incident(self, incident_id):
        return next(i for i in self.flagged_incidents if i.incident_id == incident_id)

    def read_tracked_objects(self, camera_id=None):
        return [t for t in self.tracked_objects if camera_id in (None, t.camera_id)]

    def read_confirmed_matches(self):
        return list(self.confirmed_matches)

    def read_report(self, incident_id):
        return self.reports.get(incident_id)

    def write_report(self, report):
        self.reports[report.incident_id] = report


class FakeFootageSource:
    def __init__(self):
        self.requested = []
        self.yielded = []

    def frames(self, camera_id):
        self.requested.append(camera_id)
        for index in range(2):
            frame = f"{camera_id}-frame-{index}"
            self.yielded.append(frame)
            yield frame


class FakeDetector:
    def __init__(self):
        self.seen = []
        box = BoundingBox(0, 0, 10, 10)
        self.detections = [
            Detection(box, ObjectClass.PERSON, 0.9),
            Detection(box, ObjectClass.BACKPACK, 0.9),
        ]

    def detect(self, frame):
        self.seen.append(frame)
        return self.detections


class FakeTracker:
    def __init__(self, by_camera):
        self._by_camera = by_camera
        self.calls = []

    def track(self, camera_id, detections):
        self.calls.append((camera_id, detections))
        return self._by_camera[camera_id]


class FakeMatcher:
    def __init__(self, result):
        self._result = result
        self.received = []

    def match(self, tracked_objects):
        self.received.extend(tracked_objects)
        return self._result


class FakeIncidentDetector:
    def __init__(self, incident):
        self._incident = incident
        self.calls = []

    def check(self, backpack, people):
        self.calls.append((backpack, people))
        if backpack.camera_id == "cam_a":
            return self._incident
        return None


@pytest.fixture
def world(make_tracked):
    by_camera = {
        camera: [
            make_tracked(f"{camera}-bag", camera),
            make_tracked(f"{camera}-person", camera, ObjectClass.PERSON),
        ]
        for camera in CAMERAS
    }
    bag_a, bag_b = by_camera["cam_a"][0], by_camera["cam_b"][0]
    match = ConfirmedMatch(bag_a, bag_b, similarity=0.93, time_gap_seconds=12.0)
    incident = FlaggedIncident("incident-1", bag_a, datetime(2026, 1, 1, 12, 0))

    class World:
        footage = FakeFootageSource()
        detector = FakeDetector()
        tracker = FakeTracker(by_camera)
        matcher = FakeMatcher([match])
        incidents = FakeIncidentDetector(incident)
        log = FakeEventLog()
        expected_match = match
        expected_incident = incident

        def run(self):
            Pipeline(
                self.footage,
                self.detector,
                self.tracker,
                self.matcher,
                self.incidents,
                self.log,
            ).run(CAMERAS)

    return World()


def test_given_two_cameras_when_run_then_frames_flow_through_detector_and_tracker(
    world,
):
    """Given two cameras of footage,
    When the Pipeline runs once,
    Then every frame is detected and tracked under its own camera id.
    """
    world.run()

    assert world.footage.requested == CAMERAS
    assert world.detector.seen == world.footage.yielded
    assert [c for c, _ in world.tracker.calls] == ["cam_a"] * 2 + ["cam_b"] * 2
    assert all(d == world.detector.detections for _, d in world.tracker.calls)


def test_given_people_and_bags_when_run_then_only_bags_are_persisted(world):
    """Given people and backpacks tracked on both cameras,
    When the Pipeline runs,
    Then only backpack Tracked Objects reach the Event Log.
    """
    world.run()

    written = world.log.tracked_objects
    assert {t.track_id for t in written} == {"cam_a-bag", "cam_b-bag"}
    assert all(t.object_class is ObjectClass.BACKPACK for t in written)


def test_given_people_and_bags_when_run_then_only_bags_reach_the_matcher(world):
    """Given people and backpacks tracked on both cameras,
    When the Pipeline runs,
    Then the Matcher sees both cameras' backpacks and no people.
    """
    world.run()

    assert {t.track_id for t in world.matcher.received} == {"cam_a-bag", "cam_b-bag"}


def test_given_bags_when_run_then_each_is_checked_against_same_camera_people(world):
    """Given people and backpacks on both cameras,
    When the Pipeline runs,
    Then each backpack is checked against only its own camera's people.
    """
    world.run()

    assert {b.camera_id for b, _ in world.incidents.calls} == set(CAMERAS)
    for backpack, people in world.incidents.calls:
        assert backpack.object_class is ObjectClass.BACKPACK
        assert [p.track_id for p in people] == [f"{backpack.camera_id}-person"]


def test_given_a_confirmed_match_when_run_then_it_is_written(world):
    """Given the Matcher confirms a match,
    When the Pipeline runs,
    Then the Confirmed Match is written to the Event Log.
    """
    world.run()

    assert world.log.confirmed_matches == [world.expected_match]


def test_given_a_flagged_incident_when_run_then_it_is_written(world):
    """Given the Incident Detector flags a backpack,
    When the Pipeline runs,
    Then the Flagged Incident is written to the Event Log.
    """
    world.run()

    assert world.expected_incident in world.log.flagged_incidents
    assert {i.incident_id for i in world.log.flagged_incidents} == {"incident-1"}
