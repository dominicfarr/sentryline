"""Incident Fact Reader. See docs/c4/level-3-report-generator.md."""

from __future__ import annotations

from dataclasses import dataclass

from ..domain import ConfirmedMatch, DetectedCrop, FlaggedIncident, TrackedObject
from ..event_log import EventLog


@dataclass(frozen=True)
class IncidentFacts:
    """Everything the Narrative Generator and Draft Writer need, read once
    from the Event Log: the incident itself, its backpack Tracked Object(s),
    the Confirmed Match (similarity score, time gap), and the before/after
    Detected Crop thumbnails. See GLOSSARY.md: Incident Fact Reader.
    """

    incident: FlaggedIncident
    backpack_tracked_objects: list[TrackedObject]
    confirmed_match: ConfirmedMatch | None
    before_crop: DetectedCrop | None
    after_crop: DetectedCrop | None


class IncidentFactReader:
    def __init__(self, event_log: EventLog):
        self._event_log = event_log

    def read(self, incident_id: str) -> IncidentFacts:
        incident = self._event_log.read_flagged_incident(incident_id)
        backpack = incident.backpack_tracked_object

        confirmed_match = None
        for match in self._event_log.read_confirmed_matches():
            if backpack in (match.tracked_object_a, match.tracked_object_b):
                confirmed_match = match
                break

        if confirmed_match is None:
            backpack_tracked_objects = [backpack]
        else:
            other = (
                confirmed_match.tracked_object_b
                if confirmed_match.tracked_object_a == backpack
                else confirmed_match.tracked_object_a
            )
            backpack_tracked_objects = [backpack, other]

        return IncidentFacts(
            incident=incident,
            backpack_tracked_objects=backpack_tracked_objects,
            confirmed_match=confirmed_match,
            before_crop=None,
            after_crop=None,
        )
