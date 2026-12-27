"""Behaviour spec: Detector. Red until YoloDetector is implemented."""

from sentryline.domain import ObjectClass
from sentryline.pipeline.detector import YoloDetector


def test_given_person_and_backpack_in_frame_when_detected_then_both_returned():
    """Given a frame showing a person and a backpack,
    When the Detector runs once over it,
    Then both classes are among the detections.
    """
    frame = object()  # stand-in: Frame is deliberately abstract

    detections = YoloDetector().detect(frame)

    assert {d.object_class for d in detections} == {
        ObjectClass.PERSON,
        ObjectClass.BACKPACK,
    }
