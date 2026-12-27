"""Draft Writer. See docs/c4/level-3-report-generator.md Design decisions
(overwrite-only regeneration; Generation Failed status; original narrative
retained for audit).
"""

from __future__ import annotations

from ..domain import AutomatedEventReport, NarrativeStatus
from ..event_log import EventLog
from .incident_fact_reader import IncidentFacts
from .narrative_generator import NarrativeResult


class DraftWriterConflict(Exception):
    """Raised when asked to overwrite a report whose `confirmed_narrative`
    is already set. See docs/c4/level-3-report-generator.md Design
    decisions: regeneration is blocked once confirmed.
    """


class DraftWriter:
    def __init__(self, event_log: EventLog):
        self._event_log = event_log

    def write(
        self, facts: IncidentFacts, narrative: NarrativeResult
    ) -> AutomatedEventReport:
        """Assembles the fact table and narrative text into the draft
        Automated Event Report and writes it to the Event Log as
        unconfirmed, overwriting any existing unconfirmed draft for this
        incident (no version history).

        If `narrative.succeeded` is False, writes NarrativeStatus
        .GENERATION_FAILED with `original_narrative` left unset, instead of
        raising past this method.

        Raises DraftWriterConflict if the existing report for this incident
        is already confirmed.
        """
        incident_id = facts.incident.incident_id
        existing = self._event_log.read_report(incident_id)
        if existing is not None and existing.is_confirmed:
            raise DraftWriterConflict()

        report = AutomatedEventReport(
            incident_id=incident_id,
            status=NarrativeStatus.DRAFTED
            if narrative.succeeded
            else NarrativeStatus.GENERATION_FAILED,
            original_narrative=narrative.text if narrative.succeeded else None,
        )
        self._event_log.write_report(report)
        return report
