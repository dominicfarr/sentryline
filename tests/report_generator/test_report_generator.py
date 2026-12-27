"""Report Generator: read facts, generate narrative, write draft."""

import pytest
from report_generator_fakes import (
    FakeDraftWriter,
    FakeFactReader,
    FakeNarrativeGenerator,
    make_facts,
)

from sentryline.domain import AutomatedEventReport, NarrativeStatus
from sentryline.report_generator import ReportGenerator
from sentryline.report_generator.narrative_generator import NarrativeResult


@pytest.mark.parametrize(
    ("narrative", "status"),
    [
        (NarrativeResult(text="Narrative."), NarrativeStatus.DRAFTED),
        (
            NarrativeResult(text=None, error="Ollama timed out"),
            NarrativeStatus.GENERATION_FAILED,
        ),
    ],
    ids=["llm-succeeds", "llm-fails"],
)
def test_given_an_incident_when_report_is_generated_then_facts_flow_to_draft(
    narrative, status
):
    """Given a Flagged Incident, when a report is generated, then facts are
    read once, passed to the Narrative Generator, then passed with its result
    (success or failure) to Draft Writer, whose report is returned.
    """
    calls: list = []
    facts = make_facts()
    written = AutomatedEventReport("inc-1", status, narrative.text)
    generator = ReportGenerator(
        FakeFactReader(facts, calls),
        FakeNarrativeGenerator(narrative, calls),
        FakeDraftWriter(written, calls),
    )

    report = generator.generate_report("inc-1")

    assert calls == [
        ("read", "inc-1"),
        ("generate", facts),
        ("write", facts, narrative),
    ]
    assert report is written
