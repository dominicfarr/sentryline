"""Incident Fact Reader: reads an incident's context from the Event Log."""

import pytest
from report_generator_fakes import FakeEventLog, make_backpack, make_incident

from sentryline.domain import ConfirmedMatch
from sentryline.report_generator.incident_fact_reader import IncidentFactReader


def test_given_a_matched_incident_when_read_then_facts_include_the_match():
    """Given a flagged backpack with a Confirmed Match on another camera,
    when its facts are read, then incident, backpacks and match are bundled.
    """
    log = FakeEventLog()
    incident = make_incident()
    seen_on_a = incident.backpack_tracked_object
    seen_on_b = make_backpack("bp-b", "cam-b")
    match = ConfirmedMatch(seen_on_a, seen_on_b, similarity=0.91, time_gap_seconds=20.0)
    log.write_tracked_object(seen_on_a)
    log.write_tracked_object(seen_on_b)
    log.write_confirmed_match(match)
    log.write_flagged_incident(incident)

    facts = IncidentFactReader(log).read("inc-1")

    assert facts.incident == incident
    assert facts.confirmed_match == match
    assert seen_on_a in facts.backpack_tracked_objects
    assert seen_on_b in facts.backpack_tracked_objects


def test_given_an_unmatched_incident_when_read_then_confirmed_match_is_none():
    """Given a single-camera incident and only an unrelated match, when its
    facts are read, then there is no match and only its own backpack.
    """
    log = FakeEventLog()
    incident = make_incident()
    other_a = make_backpack("other-a", "cam-a")
    other_b = make_backpack("other-b", "cam-b")
    log.write_tracked_object(incident.backpack_tracked_object)
    log.write_tracked_object(other_a)
    log.write_tracked_object(other_b)
    log.write_confirmed_match(
        ConfirmedMatch(other_a, other_b, similarity=0.9, time_gap_seconds=5.0)
    )
    log.write_flagged_incident(incident)

    facts = IncidentFactReader(log).read("inc-1")

    assert facts.incident == incident
    assert facts.confirmed_match is None
    assert facts.backpack_tracked_objects == [incident.backpack_tracked_object]


def test_given_an_unknown_incident_id_when_read_then_key_error_is_raised():
    """Given no Flagged Incident exists for the id,
    when its facts are read,
    then the Event Log's own not-found contract (KeyError) propagates.
    """
    with pytest.raises(KeyError):
        IncidentFactReader(FakeEventLog()).read("missing-id")


# The before/after thumbnails are optional in IncidentFacts, but neither the
# design nor the EventLog Protocol says where they come from, so no scenario
# here asserts their values.
