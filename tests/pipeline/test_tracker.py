"""Behaviour spec: Tracker. Red until ByteTracker is implemented."""

import pytest

from sentryline.domain import BoundingBox, DetectedCrop, ObjectClass
from sentryline.pipeline.detector import Detection
from sentryline.pipeline.tracker import ByteTracker


@pytest.fixture
def detections():
    return [
        Detection(BoundingBox(0, 0, 50, 120), ObjectClass.PERSON, 0.95),
        Detection(BoundingBox(200, 80, 240, 120), ObjectClass.BACKPACK, 0.95),
    ]


def test_given_both_classes_when_tracked_then_both_become_tracked_objects(detections):
    """Given detections of a person and a backpack,
    When the Tracker processes them,
    Then each class yields a Tracked Object.
    """
    tracked = ByteTracker().track("cam_a", detections)

    assert {t.object_class for t in tracked} == {
        ObjectClass.PERSON,
        ObjectClass.BACKPACK,
    }


def test_given_detections_when_tracked_then_each_has_a_representative_crop(detections):
    """Given detections from one camera,
    When the Tracker returns Tracked Objects,
    Then each carries a Detected Crop from that same camera.
    """
    tracked = ByteTracker().track("cam_a", detections)

    assert tracked
    for item in tracked:
        assert isinstance(item.representative_crop, DetectedCrop)
        assert item.representative_crop.camera_id == "cam_a"
        assert item.camera_id == "cam_a"


def test_given_same_objects_on_next_frame_when_tracked_then_ids_persist(detections):
    """Given the same objects on two consecutive frames of one camera,
    When both are tracked,
    Then the track ids are unchanged.
    """
    tracker = ByteTracker()

    first = tracker.track("cam_a", detections)
    second = tracker.track("cam_a", detections)

    assert first
    assert {t.track_id for t in first} == {t.track_id for t in second}


def test_given_two_cameras_when_tracked_then_state_is_scoped_per_camera(detections):
    """Given one Tracker fed by two cameras,
    When each camera's detections are tracked,
    Then every Tracked Object belongs only to the camera that produced it.
    """
    tracker = ByteTracker()

    from_a = tracker.track("cam_a", detections)
    from_b = tracker.track("cam_b", detections)

    assert from_a and from_b
    assert {t.camera_id for t in from_a} == {"cam_a"}
    assert {t.camera_id for t in from_b} == {"cam_b"}
