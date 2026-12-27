"""Behaviour spec: Incident Detector.

The skeleton has only the IncidentDetector Protocol (no concrete adapter), so
the `detector` fixture raises and the rule scenarios are red. Replace the
fixture body once an adapter exists.

Assumption, not in the skeleton: `check` is called once per frame, is stateful
per backpack, and elapsed time is frame_index / FPS.
"""

import inspect

import pytest

from sentryline.domain import FlaggedIncident, ObjectClass
from sentryline.pipeline.incident_detector import (
    DURATION_THRESHOLD_SECONDS,
    PROXIMITY_THRESHOLD_PIXELS,
    IncidentDetector,
    centroid_distance,
)

FPS = 30
NEAR = PROXIMITY_THRESHOLD_PIXELS / 2
FAR = PROXIMITY_THRESHOLD_PIXELS * 2
LIMIT = int(DURATION_THRESHOLD_SECONDS)


@pytest.fixture
def detector() -> IncidentDetector:
    raise NotImplementedError("no concrete IncidentDetector in the skeleton")


@pytest.fixture
def watch(detector, make_tracked):
    """Feed one check per second; `offsets_at(second)` lists each person's
    horizontal distance from the backpack. Returns every incident raised.
    """

    def _watch(last_second, offsets_at):
        results = []
        for second in range(last_second + 1):
            frame = second * FPS
            backpack = make_tracked("bag", x=500, frame_index=frame)
            people = [
                make_tracked(
                    f"p{i}",
                    object_class=ObjectClass.PERSON,
                    x=500 + offset,
                    frame_index=frame,
                )
                for i, offset in enumerate(offsets_at(second))
            ]
            results.append(detector.check(backpack, people))
        return [r for r in results if r is not None]

    return _watch


def test_given_two_boxes_when_measured_then_distance_is_between_centroids(
    make_tracked,
):
    """Given centroids offset by (30, 40),
    When measured,
    Then the distance is 50 pixels.
    """
    a = make_tracked(x=100, y=100)
    b = make_tracked(x=130, y=140)

    assert centroid_distance(a, b) == pytest.approx(50.0)


def test_given_nobody_near_when_longer_than_threshold_then_flagged(watch):
    """Given a backpack with no people at all,
    When more than the duration threshold passes,
    Then a Flagged Incident is raised for that backpack.
    """
    incidents = watch(LIMIT + 1, lambda s: [])

    assert incidents
    assert isinstance(incidents[0], FlaggedIncident)
    assert incidents[0].backpack_tracked_object.track_id == "bag"
    assert incidents[0].duration_threshold_seconds == DURATION_THRESHOLD_SECONDS


def test_given_only_distant_person_when_longer_than_threshold_then_flagged(watch):
    """Given a person who stays beyond the Proximity Threshold,
    When more than the duration threshold passes,
    Then the backpack is flagged.
    """
    assert watch(LIMIT + 1, lambda s: [FAR])


def test_given_nobody_near_when_not_longer_than_threshold_then_not_flagged(watch):
    """Given an unattended backpack,
    When exactly the duration threshold has passed (not longer),
    Then nothing is flagged.
    """
    assert watch(LIMIT, lambda s: []) == []


def test_given_person_stays_near_when_time_passes_then_not_flagged(watch):
    """Given a person within the Proximity Threshold throughout,
    When well over the duration threshold passes,
    Then nothing is flagged.
    """
    assert watch(LIMIT * 3, lambda s: [NEAR]) == []


def test_given_one_of_several_people_near_when_time_passes_then_not_flagged(watch):
    """Given one person near and another far,
    When well over the duration threshold passes,
    Then nothing is flagged.
    """
    assert watch(LIMIT * 3, lambda s: [FAR, NEAR]) == []


def test_given_person_returns_in_time_when_they_leave_again_then_clock_restarts(
    watch,
):
    """Given a person who comes back just before the threshold,
    When each unattended stretch is shorter than the threshold,
    Then nothing is flagged even though the total is longer.
    """
    back_at = LIMIT - 1

    incidents = watch(back_at * 2, lambda s: [NEAR] if s == back_at else [])

    assert incidents == []


def test_incident_detector_check_cannot_be_handed_an_event_log():
    """Given the IncidentDetector seam,
    When its `check` signature is inspected,
    Then it takes only in-memory Tracked Objects, so `person` objects have
    no route to persistence through it.
    """
    parameters = inspect.signature(IncidentDetector.check).parameters

    assert list(parameters) == ["self", "backpack", "people"]
    assert parameters["backpack"].annotation == "TrackedObject"
    assert parameters["people"].annotation == "list[TrackedObject]"
