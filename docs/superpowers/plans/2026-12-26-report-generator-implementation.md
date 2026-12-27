# Report Generator Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Turn the Report Generator's 11 currently-red tests green (2 are already green and need no task): Incident Fact Reader, Draft Writer, and the `ReportGenerator.generate_report` orchestration.

**Architecture:** Three tasks in dependency order. `ReportGenerator.generate_report` (Task 3) is the outer-loop test, already written entirely against fakes for its three collaborators — it proves the call order and data flow (`read` → `generate` → `write`), not any collaborator's internals. Tasks 1–2 are the inner loop. `NarrativeGenerator`/`OllamaClient` is deliberately out of scope here: no test anywhere in the suite exercises it directly, so it stays a stub until the e2e/integration phase, when a real local Ollama server exists to test against.

**Tech Stack:** Python 3.11, pytest, ruff/ty/bandit.

**Spec:** `docs/c4/level-3-report-generator.md`, `docs/risks.md` (point 2, the audit-trail motivation), `GLOSSARY.md` (Report Generator, Incident Fact Reader, Narrative Generator, Draft Writer, Automated Event Report, Generation Failed), and the tests under `tests/report_generator/` — those tests are this plan's executable spec.

## Global Constraints

- Commit type is `chore`, no scope — same reasoning as the Pipeline plan: nothing here is operator-visible yet.
- Don't edit any existing test or fake in `tests/report_generator/` (including `report_generator_fakes.py`) — if one looks wrong, stop and flag it.
- Every task's last check before commit: `uv run ruff check . && uv run ruff format --check . && uv run ty check src && uv run bandit -r src -q`, the task's own test file green, and `uv run pytest tests/report_generator -q` not regressing anything already green.
- `OllamaClient.generate` stays `NotImplementedError` after this plan — not a gap, a deliberate scope boundary (see Architecture above).

## Review Focus

- **Unknown-`incident_id` contracts are undefined across this whole subsystem** (what does `IncidentFactReader.read` do for an incident that was never flagged? What does `DraftWriter.write` do?). **Partly addressed in this plan**: Task 1 adds a test pinning `IncidentFactReader.read` to propagate `KeyError` (the natural behavior of `FakeEventLog.read_flagged_incident`'s dict subscript), and documents it on the `EventLog` Protocol. `DraftWriter.write` for an unknown incident isn't separately addressed — it never calls `read_flagged_incident` itself, only `read_report`/`write_report`, which already tolerate a missing entry by design (`read_report` returns `None`).
- **Before/after crop thumbnails have no source anywhere** — `EventLog` has no method or field to supply them. Not addressed in this plan; `IncidentFacts.before_crop`/`after_crop` stay always `None`, matching what the existing tests already assert (nothing).
- **`AutomatedEventReport` has no fact-table fields** (flag time, camera labels, similarity score, crop thumbnails) that `GLOSSARY.md`'s own Draft Writer / Automated Event Report entries describe as part of the report. Not addressed in this plan — adding them is a domain-model change with no owning test yet, and risks widening scope mid-implementation; flagged for a future design round rather than invented here.
- **Multiple Confirmed Matches on one incident has no defined resolution.** `IncidentFactReader`'s two existing tests only ever have zero or one match per incident. Task 1's implementation picks "first match found involving the incident's own backpack" without a test pinning that choice — documented as an explicit, arbitrary tie-break in the task, not a hidden assumption.
- **`NarrativeGenerator`/`OllamaClient` has no test at all**, as already noted in Architecture — not a gap this plan is responsible for closing.

---

### Task 1: Incident Fact Reader

**Files:**
- Modify: `src/sentryline/report_generator/incident_fact_reader.py` (`IncidentFactReader.read`)
- Modify: `tests/report_generator/test_incident_fact_reader.py` (add one new test, below)

**Interfaces:**
- Consumes: `EventLog` (`read_flagged_incident`, `read_tracked_objects`, `read_confirmed_matches`), `IncidentFacts`, `FlaggedIncident`, `ConfirmedMatch`, `TrackedObject` (all already defined)
- Produces: `IncidentFactReader(event_log).read(incident_id: str) -> IncidentFacts`, consumed by Task 3 only through a fake

- [ ] **Step 1: Confirm red**
  Run: `uv run pytest tests/report_generator/test_incident_fact_reader.py -v`
  Expected: 2 FAIL
- [ ] **Step 2: Write the new failing test (Review Focus item 1)**
  ```python
  def test_given_an_unknown_incident_id_when_read_then_key_error_is_raised():
      """Given no Flagged Incident exists for the id,
      when its facts are read,
      then the Event Log's own not-found contract (KeyError) propagates.
      """
      with pytest.raises(KeyError):
          IncidentFactReader(FakeEventLog()).read("missing-id")
  ```
  (needs `import pytest` added to the test file)
- [ ] **Step 3: Run to verify it fails for the right reason**
  Run: `uv run pytest tests/report_generator/test_incident_fact_reader.py -v`
  Expected: 3 FAIL (the new one fails with `NotImplementedError`, not yet `KeyError`, since `read` isn't implemented)
- [ ] **Step 4: Implement `IncidentFactReader.read`**
  `incident = self._event_log.read_flagged_incident(incident_id)` (propagates `KeyError` naturally — satisfies Step 2 once this line exists, no extra handling needed). Find a `ConfirmedMatch` from `self._event_log.read_confirmed_matches()` where either side equals `incident.backpack_tracked_object` (by `track_id`); if one or more exist, take the first (documented arbitrary tie-break, Review Focus item 4) as `confirmed_match`, and set `backpack_tracked_objects` to `[incident.backpack_tracked_object, <the other side of that match>]`; if none exist, `confirmed_match = None` and `backpack_tracked_objects = [incident.backpack_tracked_object]`. `before_crop`/`after_crop` are always `None` (Review Focus item 2). Also add a one-line docstring note on `EventLog.read_flagged_incident` in `event_log.py` stating it raises `KeyError` for an unknown id.
- [ ] **Step 5: Confirm green**
  Run: `uv run pytest tests/report_generator/test_incident_fact_reader.py -v` → 3 PASS
- [ ] **Step 6: Local gate**
- [ ] **Step 7: Commit**
  `git add src/sentryline/report_generator/incident_fact_reader.py src/sentryline/event_log.py tests/report_generator/test_incident_fact_reader.py`
  `git commit -m "chore(report-generator): implement Incident Fact Reader"`

---

### Task 2: Draft Writer

**Files:**
- Modify: `src/sentryline/report_generator/draft_writer.py` (`DraftWriter.write`)
- Test: `tests/report_generator/test_draft_writer.py` (existing, unmodified)

**Interfaces:**
- Consumes: `EventLog` (`read_report`, `write_report`), `AutomatedEventReport`, `NarrativeStatus`, `NarrativeResult`, `IncidentFacts`, `DraftWriterConflict` (already defined)
- Produces: `DraftWriter(event_log).write(facts: IncidentFacts, narrative: NarrativeResult) -> AutomatedEventReport`, consumed by Task 3 only through a fake

- [ ] **Step 1: Confirm red**
  Run: `uv run pytest tests/report_generator/test_draft_writer.py -v`
  Expected: 7 FAIL
- [ ] **Step 2: Implement `DraftWriter.write`**
  `existing = self._event_log.read_report(facts.incident.incident_id)`; if `existing is not None and existing.is_confirmed`, raise `DraftWriterConflict()`. Otherwise build `AutomatedEventReport(incident_id=facts.incident.incident_id, status=NarrativeStatus.DRAFTED if narrative.succeeded else NarrativeStatus.GENERATION_FAILED, original_narrative=narrative.text if narrative.succeeded else None)` — `confirmed_narrative`/`confirmed_at` stay at their dataclass defaults (`None`). Call `self._event_log.write_report(report)` and return it.
- [ ] **Step 3: Confirm green**
  Run: `uv run pytest tests/report_generator/test_draft_writer.py -v` → 7 PASS
- [ ] **Step 4: Local gate**
- [ ] **Step 5: Commit**
  `git commit -m "chore(report-generator): implement Draft Writer"`

---

### Task 3: ReportGenerator.generate_report (outer loop)

**Files:**
- Modify: `src/sentryline/report_generator/__init__.py` (`ReportGenerator.generate_report`)
- Test: `tests/report_generator/test_report_generator.py` (existing, unmodified)

**Interfaces:**
- Consumes: `IncidentFactReader`, `NarrativeGenerator`, `DraftWriter` Protocol shapes (via `self._fact_reader`, `self._narrative_generator`, `self._draft_writer`, already wired in `__init__`) — this task depends only on their *shapes*, not Tasks 1–2's concrete implementations (the test uses its own fakes)
- Produces: `ReportGenerator(...).generate_report(incident_id: str) -> AutomatedEventReport`

- [ ] **Step 1: Confirm red**
  Run: `uv run pytest tests/report_generator/test_report_generator.py -v`
  Expected: 2 FAIL
- [ ] **Step 2: Implement `ReportGenerator.generate_report`**
  ```
  facts = self._fact_reader.read(incident_id)
  narrative = self._narrative_generator.generate(facts)
  return self._draft_writer.write(facts, narrative)
  ```
  Exactly this order and these arguments — the test's `calls` list pins it precisely: `[("read", incident_id), ("generate", facts), ("write", facts, narrative)]`.
- [ ] **Step 3: Confirm green**
  Run: `uv run pytest tests/report_generator/test_report_generator.py -v` → 2 PASS
- [ ] **Step 4: Local gate**, plus full `uv run pytest tests/report_generator -q` → all 13 tests green
- [ ] **Step 5: Commit**
  `git commit -m "chore(report-generator): implement ReportGenerator orchestration"`
