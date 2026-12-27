"""The Event Log seam: the one shared store every container reads from or
writes to. See docs/c4/level-2-container.md and GLOSSARY.md: Event Log.

This is an interface only — no SQLite implementation here. A concrete
adapter (e.g. SqliteEventLog) would implement this Protocol.
"""

from __future__ import annotations

from typing import Protocol

from .domain import (
    AutomatedEventReport,
    ConfirmedMatch,
    FlaggedIncident,
    TrackedObject,
)


class EventLog(Protocol):
    """Only `backpack` Tracked Objects are ever written here — see
    docs/c4/level-3-pipeline.md's scope clarification. `person` Tracked
    Objects used by the Incident Detector never reach this seam.
    """

    def write_tracked_object(self, tracked_object: TrackedObject) -> None: ...

    def write_confirmed_match(self, match: ConfirmedMatch) -> None: ...

    def write_flagged_incident(self, incident: FlaggedIncident) -> None: ...

    def read_flagged_incident(self, incident_id: str) -> FlaggedIncident:
        """Raises KeyError if no Flagged Incident exists for incident_id."""
        ...

    def read_tracked_objects(
        self, camera_id: str | None = None
    ) -> list[TrackedObject]: ...

    def read_confirmed_matches(self) -> list[ConfirmedMatch]: ...

    def read_report(self, incident_id: str) -> AutomatedEventReport | None: ...

    def write_report(self, report: AutomatedEventReport) -> None:
        """Overwrite-only, with one guard: refuses to replace
        `original_narrative` once `confirmed_narrative` is set. See
        docs/c4/level-3-report-generator.md Design decisions.
        """
        ...
