"""Behaviour of the Incident Timeline Reconstruction Tab, which is read-only.

The shape of a timeline entry is not designed yet, so nothing is asserted
about the returned items.
"""

from sentryline.operator_dashboard.timeline_tab import (
    IncidentTimelineReconstructionTab,
)


def test_given_a_flagged_incident_when_timeline_built_then_read_without_writing(
    event_log, clip_player
):
    # Given a Flagged Incident in the Event Log
    tab = IncidentTimelineReconstructionTab(event_log, clip_player)

    # When its timeline is reconstructed
    tab.timeline("incident-1")

    # Then the Event Log was consulted and nothing was written
    assert event_log.calls
    assert not [c for c in event_log.calls if c.startswith("write_")]
