"""Shared builders for the Pipeline behaviour specs."""

import pytest

from sentryline.domain import BoundingBox, DetectedCrop, ObjectClass, TrackedObject


@pytest.fixture
def make_tracked():
    """Build a TrackedObject with a box centred on (x, y)."""

    def _make(
        track_id="1",
        camera_id="cam_a",
        object_class=ObjectClass.BACKPACK,
        x=100.0,
        y=100.0,
        frame_index=0,
        image_path=None,
    ):
        box = BoundingBox(x - 10, y - 10, x + 10, y + 10)
        path = image_path or f"crops/{camera_id}_{track_id}.png"
        crop = DetectedCrop(camera_id, frame_index, box, path)
        return TrackedObject(track_id, camera_id, object_class, crop)

    return _make
