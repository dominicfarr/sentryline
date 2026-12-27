"""Narrative Generator seam -> Ollama Client adapter. See
docs/c4/level-3-report-generator.md and
docs/adr/0002-local-llm-for-report-drafting.md.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from .incident_fact_reader import IncidentFacts


@dataclass(frozen=True)
class NarrativeResult:
    """Success case: `text` is set, `error` is None. Failure case (design
    decision closed 2026-12-26): `text` is None and `error` describes why —
    Draft Writer writes Generation Failed from this rather than an exception
    crossing the seam. See docs/c4/level-3-report-generator.md Design
    decisions.
    """

    text: str | None
    error: str | None = None

    @property
    def succeeded(self) -> bool:
        return self.text is not None and self.error is None


class NarrativeGenerator(Protocol):
    def generate(self, facts: IncidentFacts) -> NarrativeResult: ...


class OllamaClient:
    """Concrete adapter: builds the prompt from the facts, calls Ollama
    (qwen3:8b), returns narrative text or a failure. See
    docs/adr/0002-local-llm-for-report-drafting.md.
    """

    def __init__(self, host: str = "http://localhost:11434", model: str = "qwen3:8b"):
        self._host = host
        self._model = model

    def generate(self, facts: IncidentFacts) -> NarrativeResult:
        raise NotImplementedError
