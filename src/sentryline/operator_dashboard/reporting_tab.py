"""Automated Event Reporting Tab. See
docs/c4/level-3-operator-dashboard.md's Design decision (confirming an edit
doesn't erase the original).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import UTC, datetime
from typing import Protocol

from ..domain import AutomatedEventReport
from ..event_log import EventLog


class ReportGeneratorClient(Protocol):
    """What this tab calls on demand. The real implementation is
    sentryline.report_generator.ReportGenerator; this narrower Protocol
    keeps the Dashboard decoupled from Report Generator's internals, same
    as the C4 Level 2 arrow 'requests narrative ... on demand'.
    """

    def generate_report(self, incident_id: str) -> AutomatedEventReport: ...


class AutomatedEventReportingTab:
    """Reads Flagged Incidents and any existing report, triggers Report
    Generator on demand, renders the editable narrative and fact table
    (including a retryable Generation Failed state), and writes Operator
    Confirmation. See GLOSSARY.md: Automated Event Reporting Tab.
    """

    def __init__(self, event_log: EventLog, report_generator: ReportGeneratorClient):
        self._event_log = event_log
        self._report_generator = report_generator

    def request_report(self, incident_id: str) -> AutomatedEventReport:
        """Triggers Report Generator on demand. Not offered once the
        existing report is confirmed — see
        docs/c4/level-3-report-generator.md Design decisions.
        """
        existing = self._event_log.read_report(incident_id)
        if existing is not None and existing.is_confirmed:
            return existing
        return self._report_generator.generate_report(incident_id)

    def confirm(
        self, incident_id: str, confirmed_narrative: str
    ) -> AutomatedEventReport:
        """Writes Operator Confirmation: `confirmed_narrative` as its own
        field on the Automated Event Report, never touching
        `original_narrative`. See GLOSSARY.md: Operator Confirmation.
        """
        existing = self._event_log.read_report(incident_id)
        if existing is None:
            raise ValueError(
                f"no report exists for incident_id {incident_id!r}; confirm() "
                "requires an existing report (see implementation plan's "
                "Review Focus on undesigned contracts)"
            )
        updated = replace(
            existing,
            confirmed_narrative=confirmed_narrative,
            confirmed_at=datetime.now(UTC),
        )
        self._event_log.write_report(updated)
        return updated
