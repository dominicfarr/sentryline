"""Detector: wraps pretrained YOLO. See docs/c4/level-3-pipeline.md."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from ..domain import BoundingBox, ObjectClass
from .footage_source import Frame


@dataclass(frozen=True)
class Detection:
    bounding_box: BoundingBox
    object_class: ObjectClass
    confidence: float


class Detector(Protocol):
    """Runs on both `person` and `backpack` classes — detecting `person`
    costs nothing extra on a pretrained model, and the Flagged Incident rule
    needs it. See GLOSSARY.md: Detector.
    """

    def detect(self, frame: Frame) -> list[Detection]: ...


class YoloDetector:
    """Concrete adapter wrapping pretrained YOLO. We train nothing.

    Placeholder: returns a fixed set of detections regardless of the frame,
    pending real YOLO inference and real decoded-frame integration.
    """

    def detect(self, frame: Frame) -> list[Detection]:
        return [
            Detection(
                bounding_box=BoundingBox(x1=0, y1=0, x2=10, y2=20),
                object_class=ObjectClass.PERSON,
                confidence=0.9,
            ),
            Detection(
                bounding_box=BoundingBox(x1=12, y1=8, x2=18, y2=14),
                object_class=ObjectClass.BACKPACK,
                confidence=0.8,
            ),
        ]
