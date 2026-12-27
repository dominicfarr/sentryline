"""Behaviour spec: Matcher. Red until ClipMatcher is implemented.

The skeleton gives no way to inject a similarity score or a timestamp, so
these scenarios express "similar" as a shared crop image, "dissimilar" as
different images, and "too late" as a very large frame-index gap.
"""

from sentryline.domain import ObjectClass
from sentryline.pipeline.matcher import (
    SIMILARITY_THRESHOLD,
    TIME_WINDOW_SECONDS,
    ClipMatcher,
)

SAME_BAG = "crops/red_backpack.png"
OTHER_BAG = "crops/black_backpack.png"
FAR_FUTURE_FRAME = 1_000_000  # beyond the window at any plausible frame rate


def meets_confirmed_match_rule(match):
    """The expected rule from GLOSSARY.md: Confirmed Match (both bars)."""
    return (
        match.similarity >= SIMILARITY_THRESHOLD
        and match.time_gap_seconds <= TIME_WINDOW_SECONDS
    )


def test_given_same_bag_on_two_cameras_in_window_when_matched_then_confirmed(
    make_tracked,
):
    """Given one backpack seen by both cameras close together in time,
    When matched,
    Then exactly one Confirmed Match links them and it clears both bars.
    """
    a = make_tracked(camera_id="cam_a", image_path=SAME_BAG)
    b = make_tracked(camera_id="cam_b", image_path=SAME_BAG, frame_index=30)

    matches = ClipMatcher().match([a, b])

    assert len(matches) == 1
    pair = (matches[0].tracked_object_a, matches[0].tracked_object_b)
    assert {t.camera_id for t in pair} == {"cam_a", "cam_b"}
    assert meets_confirmed_match_rule(matches[0])


def test_given_dissimilar_bags_when_matched_then_candidate_is_not_surfaced(
    make_tracked,
):
    """Given two different backpacks within the time window,
    When matched,
    Then the Candidate Match does not appear in the result.
    """
    a = make_tracked(camera_id="cam_a", image_path=SAME_BAG)
    b = make_tracked(camera_id="cam_b", image_path=OTHER_BAG, frame_index=30)

    assert ClipMatcher().match([a, b]) == []


def test_given_similar_bags_outside_window_when_matched_then_not_surfaced(
    make_tracked,
):
    """Given identical-looking backpacks seen too far apart in time,
    When matched,
    Then the Candidate Match does not appear in the result.
    """
    a = make_tracked(camera_id="cam_a", image_path=SAME_BAG)
    b = make_tracked(
        camera_id="cam_b", image_path=SAME_BAG, frame_index=FAR_FUTURE_FRAME
    )

    assert ClipMatcher().match([a, b]) == []


def test_given_mixed_pairs_when_matched_then_every_result_clears_both_bars(
    make_tracked,
):
    """Given a mix of matching and non-matching backpacks,
    When matched,
    Then every returned Confirmed Match satisfies threshold and window.
    """
    objects = [
        make_tracked("1", "cam_a", image_path=SAME_BAG),
        make_tracked("2", "cam_b", image_path=SAME_BAG, frame_index=30),
        make_tracked("3", "cam_b", image_path=OTHER_BAG, frame_index=30),
    ]

    matches = ClipMatcher().match(objects)

    assert matches
    assert all(meets_confirmed_match_rule(m) for m in matches)


def test_given_identical_bags_on_one_camera_when_matched_then_no_match(make_tracked):
    """Given two identical-looking backpacks from the same camera,
    When matched,
    Then nothing is confirmed: matching is cross-camera only.
    """
    objects = [
        make_tracked("1", "cam_a", image_path=SAME_BAG),
        make_tracked("2", "cam_a", image_path=SAME_BAG),
    ]

    assert ClipMatcher().match(objects) == []


def test_given_people_on_two_cameras_when_matched_then_no_match(make_tracked):
    """Given identical person crops on two cameras,
    When passed to the Matcher,
    Then no match is ever produced for people.
    """
    objects = [
        make_tracked("1", "cam_a", ObjectClass.PERSON, image_path="crops/p.png"),
        make_tracked("2", "cam_b", ObjectClass.PERSON, image_path="crops/p.png"),
    ]

    assert ClipMatcher().match(objects) == []
