"""Behaviour of the Automated Event Reporting Tab.

Contract choice (undecided in the design): the docs say regeneration is "not
offered" once a report is confirmed, but not what `request_report` does if
called anyway. These tests specify a no-op: return the existing confirmed
report and do not call the Report Generator. Returning it is safe to repeat
(for example on a Streamlit rerun), keeps the confirmed record intact, and
needs no new exception type. Raising would be the other defensible choice.
"""

from datetime import datetime

from sentryline.domain import AutomatedEventReport, NarrativeStatus
from sentryline.operator_dashboard.reporting_tab import AutomatedEventReportingTab

ORIGINAL = "A backpack was left unattended near camera A."
EDITED = "A black backpack was left unattended near the camera A entrance."


def _drafted():
    return AutomatedEventReport(
        incident_id="incident-1",
        status=NarrativeStatus.DRAFTED,
        original_narrative=ORIGINAL,
    )


def test_given_confirmed_report_when_requested_then_returned_without_regenerating(
    event_log, report_generator
):
    # Given a report the Operator has already confirmed
    confirmed = _drafted()
    confirmed.confirmed_narrative = EDITED
    confirmed.confirmed_at = datetime(2026, 1, 1, 12, 5)
    event_log.reports["incident-1"] = confirmed
    tab = AutomatedEventReportingTab(event_log, report_generator)

    # When a report is requested again
    result = tab.request_report("incident-1")

    # Then the confirmed report comes back and nothing is regenerated
    assert result == confirmed
    assert report_generator.requested == []
    assert event_log.reports["incident-1"] == confirmed


def test_given_generation_failed_report_when_requested_then_generation_is_retried(
    event_log, report_generator
):
    # Given an earlier attempt ended in Generation Failed
    event_log.reports["incident-1"] = AutomatedEventReport(
        incident_id="incident-1", status=NarrativeStatus.GENERATION_FAILED
    )
    tab = AutomatedEventReportingTab(event_log, report_generator)

    # When a report is requested again
    result = tab.request_report("incident-1")

    # Then the Report Generator is called and the new draft is returned
    assert report_generator.requested == ["incident-1"]
    assert result.status is NarrativeStatus.DRAFTED
    assert result.original_narrative == "Freshly generated narrative."


def test_given_no_report_when_requested_then_generator_result_is_returned(
    event_log, report_generator
):
    # Given no report exists for the incident
    tab = AutomatedEventReportingTab(event_log, report_generator)

    # When a report is requested
    result = tab.request_report("incident-1")

    # Then the Report Generator is called once and its draft is returned
    assert report_generator.requested == ["incident-1"]
    assert result.original_narrative == "Freshly generated narrative."
    assert not result.is_confirmed


def test_given_edited_narrative_when_confirmed_then_original_is_preserved(
    event_log, report_generator
):
    # Given an unconfirmed draft, and an Operator who has edited its text
    event_log.reports["incident-1"] = _drafted()
    tab = AutomatedEventReportingTab(event_log, report_generator)

    # When the Operator confirms the edited text
    result = tab.confirm("incident-1", EDITED)

    # Then both what is returned and what is persisted hold the two narratives
    # side by side: the draft an Operator signed off on, and what the LLM said
    for report in (result, event_log.reports["incident-1"]):
        assert report.confirmed_narrative == EDITED
        assert report.original_narrative == ORIGINAL
        assert isinstance(report.confirmed_at, datetime)
        assert report.is_confirmed
    assert report_generator.requested == []
