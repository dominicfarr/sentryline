"""Report Generator: composes Incident Fact Reader, Narrative Generator, and
Draft Writer behind one on-demand entry point. Triggered by the Operator
Dashboard, not automatically by the Pipeline — nothing is drafted until an
Operator asks for it. See docs/c4/level-2-container.md and
docs/c4/level-3-report-generator.md.
"""

from __future__ import annotations

from ..domain import AutomatedEventReport
from .draft_writer import DraftWriter
from .incident_fact_reader import IncidentFactReader
from .narrative_generator import NarrativeGenerator


class ReportGenerator:
    def __init__(
        self,
        fact_reader: IncidentFactReader,
        narrative_generator: NarrativeGenerator,
        draft_writer: DraftWriter,
    ):
        self._fact_reader = fact_reader
        self._narrative_generator = narrative_generator
        self._draft_writer = draft_writer

    def generate_report(self, incident_id: str) -> AutomatedEventReport:
        """Reads facts, requests a narrative, writes the draft. See
        docs/c4/level-3-report-generator.md's Diagram for the call order
        this method stands in for.
        """
        facts = self._fact_reader.read(incident_id)
        narrative = self._narrative_generator.generate(facts)
        return self._draft_writer.write(facts, narrative)
