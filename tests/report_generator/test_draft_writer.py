"""Draft Writer: writes drafts, Generation Failed, and guards confirmations."""

from datetime import datetime

import pytest
from report_generator_fakes import FakeEventLog, make_facts

from sentryline.domain import AutomatedEventReport, NarrativeStatus
from sentryline.report_generator.draft_writer import DraftWriter, DraftWriterConflict
from sentryline.report_generator.narrative_generator import NarrativeResult

SUCCESS = NarrativeResult(text="New narrative.")
FAILURE = NarrativeResult(text=None, error="Ollama timed out")


def test_given_a_successful_narrative_when_written_then_report_is_drafted():
    """Given a successful narrative, when written, then an unconfirmed
    Drafted report holding it as the original is stored and returned.
    """
    log = FakeEventLog()

    report = DraftWriter(log).write(make_facts(), SUCCESS)

    assert report.incident_id == "inc-1"
    assert report.status == NarrativeStatus.DRAFTED
    assert report.original_narrative == "New narrative."
    assert report.confirmed_narrative is None
    assert report.confirmed_at is None
    assert log.read_report("inc-1") == report


def test_given_a_failed_narrative_when_written_then_status_is_generation_failed():
    """Given a failed narrative, when written, then Generation Failed is
    stored in place of a narrative and nothing is raised.
    """
    log = FakeEventLog()

    report = DraftWriter(log).write(make_facts(), FAILURE)

    assert report.status == NarrativeStatus.GENERATION_FAILED
    assert report.original_narrative is None
    assert report.confirmed_narrative is None
    assert log.read_report("inc-1") == report


@pytest.mark.parametrize(
    ("existing_status", "existing_text", "new_result", "new_status"),
    [
        (NarrativeStatus.DRAFTED, "Old.", SUCCESS, NarrativeStatus.DRAFTED),
        (NarrativeStatus.GENERATION_FAILED, None, SUCCESS, NarrativeStatus.DRAFTED),
        (NarrativeStatus.DRAFTED, "Old.", FAILURE, NarrativeStatus.GENERATION_FAILED),
    ],
    ids=["redraft", "retry-after-failure", "failure-over-draft"],
)
def test_given_an_unconfirmed_report_when_regenerated_then_it_is_overwritten(
    existing_status, existing_text, new_result, new_status
):
    """Given an unconfirmed report, when written again, then exactly one
    report remains for the incident and it reflects the new call.
    """
    log = FakeEventLog()
    log.write_report(AutomatedEventReport("inc-1", existing_status, existing_text))

    DraftWriter(log).write(make_facts(), new_result)

    assert list(log.reports) == ["inc-1"]
    assert log.reports["inc-1"].status == new_status
    assert log.reports["inc-1"].original_narrative == new_result.text
    assert log.reports["inc-1"].confirmed_narrative is None


@pytest.mark.parametrize("new_result", [SUCCESS, FAILURE], ids=["success", "failure"])
def test_given_a_confirmed_report_when_regenerated_then_conflict_is_raised(
    new_result,
):
    """Given a confirmed report, when written again, then DraftWriterConflict
    is raised and the stored report is untouched.
    """
    log = FakeEventLog()
    confirmed = AutomatedEventReport(
        incident_id="inc-1",
        status=NarrativeStatus.DRAFTED,
        original_narrative="Original.",
        confirmed_narrative="Edited by Operator.",
        confirmed_at=datetime(2026, 1, 15, 13, 0, 0),
    )
    log.write_report(confirmed)

    with pytest.raises(DraftWriterConflict):
        DraftWriter(log).write(make_facts(), new_result)

    assert log.reports == {"inc-1": confirmed}
    assert confirmed.original_narrative == "Original."
    assert confirmed.confirmed_narrative == "Edited by Operator."
