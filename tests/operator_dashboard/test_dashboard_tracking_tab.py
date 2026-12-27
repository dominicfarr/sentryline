"""Behaviour of the Cross-Camera Object Tracking Tab, which is read-only."""

from sentryline.operator_dashboard.tracking_tab import CrossCameraObjectTrackingTab


def test_given_objects_on_both_cameras_when_listed_then_read_without_writing(
    event_log, clip_player
):
    # Given Tracked Objects from two cameras in the Event Log
    tab = CrossCameraObjectTrackingTab(event_log, clip_player)

    # When the tab lists them
    result = tab.tracked_objects()

    # Then both cameras' objects are shown and nothing is written
    assert result == event_log.tracked_objects
    assert not [c for c in event_log.calls if c.startswith("write_")]


def test_given_a_confirmed_match_when_listed_then_read_without_writing(
    event_log, clip_player
):
    # Given a Confirmed Match in the Event Log
    tab = CrossCameraObjectTrackingTab(event_log, clip_player)

    # When the tab lists matches
    result = tab.confirmed_matches()

    # Then the match is shown and nothing is written
    assert result == event_log.confirmed_matches
    assert not [c for c in event_log.calls if c.startswith("write_")]
