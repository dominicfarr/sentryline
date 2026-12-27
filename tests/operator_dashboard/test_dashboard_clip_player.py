"""Clip Player is deliberately specified lightly. It is a playback-only seam
into Camera Footage that bypasses the Footage Source seam on purpose (see "A
choice worth naming" in docs/c4/level-3-operator-dashboard.md), so there is
little behavioural contract to specify yet.
"""

from sentryline.operator_dashboard.clip_player import ClipPlayer


def test_given_a_minimal_player_when_used_as_clip_player_then_play_is_enough(
    clip_player,
):
    # Given an object with only `play`, typed as a ClipPlayer (structural)
    player: ClipPlayer = clip_player

    # When a clip is played
    player.play("camera_a", 3.0, 8.0)

    # Then the camera and time range reach it unchanged
    assert clip_player.played == [("camera_a", 3.0, 8.0)]
