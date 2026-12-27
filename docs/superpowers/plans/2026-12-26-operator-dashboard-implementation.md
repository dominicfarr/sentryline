# Operator Dashboard Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Turn the Operator Dashboard's 7 currently-red tests green (1 is already green and needs no task, `ClipPlayer`'s structural-conformance test): Automated Event Reporting Tab, Cross-Camera Object Tracking Tab, Incident Timeline Reconstruction Tab.

**Architecture:** Three tasks, each fairly independent (no task in this plan depends on another's implementation — they share only the `FakeEventLog`/`FakeReportGeneratorClient`/`FakeClipPlayer` fixtures in `conftest.py`). There's no outer/inner loop split within this subsystem the way Pipeline and Report Generator have one each — every method here is already close to its own seam. The genuine outer loop for the whole system (Pipeline → Report Generator → Dashboard, against a real Event Log) doesn't exist yet; that's the e2e/integration phase, after all three Level 3 plans land.

**Tech Stack:** Python 3.11, pytest, ruff/ty/bandit.

**Spec:** `docs/c4/level-3-operator-dashboard.md`, `docs/risks.md` (point 2, the audit-trail motivation), `GLOSSARY.md` (Operator Dashboard, Automated Event Reporting Tab, Cross-Camera Object Tracking Tab, Incident Timeline Reconstruction Tab, Clip Player, Operator Confirmation), and the tests under `tests/operator_dashboard/` — those tests are this plan's executable spec.

## Global Constraints

- Commit type is `chore`, no scope — same reasoning as the other two plans.
- Don't edit any existing test or fake in `tests/operator_dashboard/` (including `conftest.py`).
- Every task's last check before commit: `uv run ruff check . && uv run ruff format --check . && uv run ty check src && uv run bandit -r src -q`, the task's own test file green, and `uv run pytest tests/operator_dashboard -q` not regressing anything already green.

## Review Focus

- **`request_report`'s success/retry paths can't verify persistence into the Event Log**, because `FakeReportGeneratorClient` doesn't simulate the real `ReportGenerator`'s side effect of writing a draft. Not a bug — by design, persistence is the Report Generator's responsibility and is already tested there (`report-generator` plan, Tasks 2–3). Documented here so nobody assumes this Tab writes reports itself on the success/retry path.
- **`ClipPlayer` is injected into both read-only tabs, but neither has a method that uses it**, even though the C4 diagram shows both tabs playing footage through it. Not addressed in this plan — there's no decided method shape for "play this specific match's/incident's footage" yet; that's a design question for a future round, not an implementation gap this plan can close.
- **The Incident Timeline Reconstruction Tab's return shape remains undefined.** `timeline()` stays a minimal placeholder in this plan, matching the existing test's own stated looseness ("the shape of a timeline entry is not designed yet").
- **`confirm()` has no defined behavior for an incident with no existing report, or one that's already confirmed** (a second `confirm()` call). Not addressed — inventing an exception type or overwrite rule for an untested case would be speculative design, not implementation; named here rather than silently decided.
- **`confirmed_at`'s concrete timestamp source** is addressable now, unlike the above: the existing test only asserts `isinstance(result.confirmed_at, datetime)`, not a specific value. Task 1 pins this concretely to `datetime.now(UTC)` (timezone-aware, for auditability) rather than leaving it an implementation-time improvisation.

---

### Task 1: Automated Event Reporting Tab

**Files:**
- Modify: `src/sentryline/operator_dashboard/reporting_tab.py` (`AutomatedEventReportingTab.request_report`, `.confirm`)
- Test: `tests/operator_dashboard/test_dashboard_reporting_tab.py` (existing, unmodified)

**Interfaces:**
- Consumes: `EventLog` (`read_report`, `write_report`), `ReportGeneratorClient` (`generate_report`), `AutomatedEventReport` (already defined)
- Produces: `AutomatedEventReportingTab(event_log, report_generator).request_report(incident_id: str) -> AutomatedEventReport`; `.confirm(incident_id: str, confirmed_narrative: str) -> AutomatedEventReport`

- [ ] **Step 1: Confirm red**
  Run: `uv run pytest tests/operator_dashboard/test_dashboard_reporting_tab.py -v`
  Expected: 4 FAIL
- [ ] **Step 2: Implement `request_report`**
  ```
  existing = self._event_log.read_report(incident_id)
  if existing is not None and existing.is_confirmed:
      return existing
  return self._report_generator.generate_report(incident_id)
  ```
  (the no-op-once-confirmed contract decided in the design review; the Generation-Failed and no-report cases both fall through to calling the generator, matching the test's other two scenarios)
- [ ] **Step 3: Implement `confirm`**
  ```
  from dataclasses import replace
  from datetime import UTC, datetime
  ...
  existing = self._event_log.read_report(incident_id)
  updated = replace(existing, confirmed_narrative=confirmed_narrative, confirmed_at=datetime.now(UTC))
  self._event_log.write_report(updated)
  return updated
  ```
  Note `existing.original_narrative` is untouched by `replace(...)` unless explicitly overridden, which it isn't here — that's exactly the audit-trail guarantee the test checks.
- [ ] **Step 4: Confirm green**
  Run: `uv run pytest tests/operator_dashboard/test_dashboard_reporting_tab.py -v` → 4 PASS
- [ ] **Step 5: Local gate**
- [ ] **Step 6: Commit**
  `git commit -m "chore(operator-dashboard): implement Automated Event Reporting Tab"`

---

### Task 2: Cross-Camera Object Tracking Tab

**Files:**
- Modify: `src/sentryline/operator_dashboard/tracking_tab.py` (`CrossCameraObjectTrackingTab.tracked_objects`, `.confirmed_matches`)
- Test: `tests/operator_dashboard/test_dashboard_tracking_tab.py` (existing, unmodified)

**Interfaces:**
- Consumes: `EventLog` (`read_tracked_objects`, `read_confirmed_matches`)
- Produces: `.tracked_objects() -> list[TrackedObject]`; `.confirmed_matches() -> list[ConfirmedMatch]`

- [ ] **Step 1: Confirm red**
  Run: `uv run pytest tests/operator_dashboard/test_dashboard_tracking_tab.py -v`
  Expected: 2 FAIL
- [ ] **Step 2: Implement both methods as direct pass-throughs**
  `return self._event_log.read_tracked_objects()` and `return self._event_log.read_confirmed_matches()` respectively — read-only, no write call anywhere in either body.
- [ ] **Step 3: Confirm green**
  Run: `uv run pytest tests/operator_dashboard/test_dashboard_tracking_tab.py -v` → 2 PASS
- [ ] **Step 4: Local gate**
- [ ] **Step 5: Commit**
  `git commit -m "chore(operator-dashboard): implement Cross-Camera Object Tracking Tab"`

---

### Task 3: Incident Timeline Reconstruction Tab

**Files:**
- Modify: `src/sentryline/operator_dashboard/timeline_tab.py` (`IncidentTimelineReconstructionTab.timeline`)
- Test: `tests/operator_dashboard/test_dashboard_timeline_tab.py` (existing, unmodified)

**Interfaces:**
- Consumes: `EventLog` (`read_flagged_incident`)
- Produces: `.timeline(incident_id: str) -> list[Any]`

- [ ] **Step 1: Confirm red**
  Run: `uv run pytest tests/operator_dashboard/test_dashboard_timeline_tab.py -v`
  Expected: 1 FAIL
- [ ] **Step 2: Implement a minimal, honest placeholder**
  `self._event_log.read_flagged_incident(incident_id)` (satisfies "the Event Log was consulted"), then `return []` — documented in the method's docstring as a placeholder pending the timeline-entry shape being designed (Review Focus, item 3), not a real reconstruction.
- [ ] **Step 3: Confirm green**
  Run: `uv run pytest tests/operator_dashboard/test_dashboard_timeline_tab.py -v` → 1 PASS
- [ ] **Step 4: Local gate**, plus full `uv run pytest tests/operator_dashboard -q` → all 8 tests green
- [ ] **Step 5: Commit**
  `git commit -m "chore(operator-dashboard): implement Incident Timeline Reconstruction Tab placeholder"`
