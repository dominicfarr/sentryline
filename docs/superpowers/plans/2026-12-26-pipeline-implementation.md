# Pipeline Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Turn the Pipeline's 25 already-written, currently-red tests green: Detector, Tracker, Matcher, Incident Detector, and the `Pipeline.run` orchestration that wires them together.

**Architecture:** Five tasks, in dependency order: the four leaf components first (each independently testable against its own test file), then `Pipeline.run` last as the outer-loop test that was already written using fakes for every collaborator — it proves the wiring, not the components' internals. This is double-loop TDD in miniature: Tasks 1–4 are the inner loop, Task 5 is the outer loop, and it goes green last, for free, once the inner pieces and the orchestration body both exist.

**Tech Stack:** Python 3.11, pytest, ruff/ty/bandit (already configured in `pyproject.toml`).

**Spec:** `docs/c4/level-3-pipeline.md`, `GLOSSARY.md` (Tracked Object, Confirmed Match, Candidate Match, Flagged Incident, Proximity Threshold, Pipeline, Detector, Tracker, Matcher, Incident Detector), and the tests under `tests/pipeline/` — those tests are this plan's executable spec; nothing here rewrites them.

## Global Constraints

- Every task's commit type is `chore`, not `feat`/`fix` — per `CONTRIBUTING.md`, those two are reserved for behavior an Operator can see, and nothing in this plan is operator-visible until the e2e/integration phase (a separate, later plan) makes the whole system actually runnable against real footage. No commit scope either — `commitlint.config.mjs`'s `scope-enum` doesn't yet include domain scopes like `pipeline`; adding them is a separate, optional chore, not part of this plan.
- Tests already exist (written in a prior session) and are not to be edited to make them pass, with one named exception: Task 4 explicitly replaces a fixture body the test file's own docstring invites replacing ("Replace the fixture body once an adapter exists"). If any other test looks wrong while implementing, stop and flag it — don't edit it unilaterally.
- Every task's last check before commit: `uv run ruff check . && uv run ruff format --check . && uv run ty check src && uv run bandit -r src -q`, plus the task's own test file green and the full `uv run pytest tests/pipeline -q` not regressing any test that was already green.
- No real YOLO (`ultralytics`), ByteTrack, or CLIP model gets integrated in this plan. Every adapter implemented here is a deliberate, documented placeholder sufficient to satisfy the already-written tests honestly — not sufficient to run against real video. Real model integration is explicitly the next, separate e2e/integration plan, once real clip fixtures exist.

## Review Focus

- **Footage Source / `RecordedClipAdapter` has zero test coverage anywhere in the 46 existing tests.** No scenario specifies what `.frames(camera_id)` should yield for a real clip file, in what format, or how it signals end-of-clip. Not addressed in this plan — there's no fixture video to test against yet. Flagging so it isn't silently forgotten: this is the first thing the e2e/integration plan needs to design.
- **`Detector`'s one test can't distinguish real YOLO inference from a hardcoded stub** (`frame = object()`, no real image data, no assertion on bounding boxes). Task 1's implementation is explicitly a documented placeholder for this reason — "green" here does not mean "integrated with YOLO."
- **`Matcher`'s similarity is stood in for by image-path equality**, not a real CLIP embedding/cosine similarity. Task 3 documents this as a placeholder; real CLIP integration is deferred to the e2e/integration plan, same reasoning as Detector.
- **FPS/time mapping was a hidden, test-only assumption** (`IncidentDetector`'s test hardcodes `FPS = 30` and computes elapsed time as `frame_index / FPS`, and `Matcher`'s time-window check needs the same conversion but had no parameter for it anywhere in `src/`). **Addressed in this plan**: both `ClipMatcher` (Task 3) and the new Incident Detector adapter (Task 4) get an explicit `fps` constructor parameter instead of a silent assumption.
- **`Pipeline.run` has no test for a partial-run failure** (Footage Source raising mid-stream, a frame the Detector can't process). Not addressed in this plan — there's no error-handling contract decided anywhere in the design docs yet; that's a design question for a future round, not an implementation gap this plan can close on its own.

---

### Task 1: Detector

**Files:**
- Modify: `src/sentryline/pipeline/detector.py` (`YoloDetector.detect`)
- Test: `tests/pipeline/test_detector.py` (existing, unmodified)

**Interfaces:**
- Consumes: `Frame` (opaque Protocol, no members — content is irrelevant for this placeholder), `BoundingBox`, `ObjectClass`, `Detection` (all already defined in `domain.py`/`detector.py`)
- Produces: `YoloDetector().detect(frame: Frame) -> list[Detection]`, consumed by Task 5 only through fakes in tests (the real `YoloDetector` isn't exercised by `Pipeline.run`'s test at all)

- [ ] **Step 1: Confirm red**
  Run: `uv run pytest tests/pipeline/test_detector.py -v`
  Expected: FAIL (`NotImplementedError`)
- [ ] **Step 2: Implement `YoloDetector.detect`**
  Return a fixed two-item list — one `Detection(BoundingBox(...), ObjectClass.PERSON, confidence)` and one `Detection(BoundingBox(...), ObjectClass.BACKPACK, confidence)` — regardless of `frame`. Add a docstring sentence stating this is a placeholder pending real YOLO + real decoded-frame integration (Review Focus, item 2).
- [ ] **Step 3: Confirm green**
  Run: `uv run pytest tests/pipeline/test_detector.py -v` → PASS
- [ ] **Step 4: Local gate** — ruff/ty/bandit clean, full `tests/pipeline` suite not regressed
- [ ] **Step 5: Commit**
  `git add src/sentryline/pipeline/detector.py`
  `git commit -m "chore(pipeline): implement Detector placeholder"`

---

### Task 2: Tracker

**Files:**
- Modify: `src/sentryline/pipeline/tracker.py` (`ByteTracker.track`)
- Test: `tests/pipeline/test_tracker.py` (existing, unmodified)

**Interfaces:**
- Consumes: `Detection` (Task 1), `TrackedObject`, `DetectedCrop`, `BoundingBox` (domain)
- Produces: `ByteTracker().track(camera_id: str, detections: list[Detection]) -> list[TrackedObject]`, consumed by Task 5 only through fakes

- [ ] **Step 1: Confirm red**
  Run: `uv run pytest tests/pipeline/test_tracker.py -v`
  Expected: 4 FAIL (`NotImplementedError`)
- [ ] **Step 2: Implement `ByteTracker.track`**
  Keep internal state as a `dict[tuple[camera_id, object_class, bounding_box], track_id]` (a placeholder stand-in for real ByteTrack's IoU/Kalman-filter matching — document this as such, deferred to the e2e/integration plan alongside Detector). For each detection: reuse the existing `track_id` if this exact `(camera_id, object_class, bounding_box)` combination was seen before on this camera, otherwise mint a new one. Build each `TrackedObject`'s `representative_crop` from the detection's `bounding_box` plus the given `camera_id`; since neither `track()`'s signature nor the test pins a real frame index or image path, use a placeholder `frame_index=0` and a placeholder `image_path` (e.g. derived from `camera_id` and `track_id`) — document both as placeholders pending real crop extraction once Footage Source passes real frames through (Review Focus, item 2).
- [ ] **Step 3: Confirm green**
  Run: `uv run pytest tests/pipeline/test_tracker.py -v` → PASS
- [ ] **Step 4: Local gate**
- [ ] **Step 5: Commit**
  `git commit -m "chore(pipeline): implement Tracker placeholder"`

---

### Task 3: Matcher

**Files:**
- Modify: `src/sentryline/pipeline/matcher.py` (`ClipMatcher.__init__`, `ClipMatcher.match`)
- Test: `tests/pipeline/test_matcher.py` (existing, unmodified)

**Interfaces:**
- Consumes: `TrackedObject`, `ConfirmedMatch`, `ObjectClass` (domain); `SIMILARITY_THRESHOLD = 0.85`, `TIME_WINDOW_SECONDS = 60.0` (already defined in `matcher.py`)
- Produces: `ClipMatcher(fps: float = 30.0).match(tracked_objects: list[TrackedObject]) -> list[ConfirmedMatch]`, consumed by Task 5 only through fakes

- [ ] **Step 1: Confirm red**
  Run: `uv run pytest tests/pipeline/test_matcher.py -v`
  Expected: 6 FAIL
- [ ] **Step 2: Add an `fps` constructor parameter to `ClipMatcher`**
  `def __init__(self, fps: float = 30.0): self._fps = fps` (Review Focus, item 4 — makes the time/frame conversion an explicit, documented default instead of an undocumented assumption)
- [ ] **Step 3: Implement `ClipMatcher.match`**
  Filter to `ObjectClass.BACKPACK` only (never `PERSON` — confirmed by a dedicated test). Consider every cross-camera pair (different `camera_id`, use combinations not permutations — one `ConfirmedMatch` per unordered pair, never same-camera). Similarity: `1.0` if both objects' `representative_crop.image_path` are equal, else `0.0` — a documented placeholder for real CLIP cosine similarity (Review Focus, item 3). Time gap: `abs(a.representative_crop.frame_index - b.representative_crop.frame_index) / self._fps`. Keep a pair only if `similarity >= SIMILARITY_THRESHOLD and time_gap_seconds <= TIME_WINDOW_SECONDS`.
- [ ] **Step 4: Confirm green**
  Run: `uv run pytest tests/pipeline/test_matcher.py -v` → PASS
- [ ] **Step 5: Local gate**
- [ ] **Step 6: Commit**
  `git commit -m "chore(pipeline): implement Matcher placeholder with explicit fps"`

---

### Task 4: Incident Detector

**Files:**
- Modify: `src/sentryline/pipeline/incident_detector.py` (add a concrete class; implement `centroid_distance`)
- Modify: `tests/pipeline/test_incident_detector.py` (the `detector` fixture only — its own docstring invites this: "Replace the fixture body once an adapter exists")

**Interfaces:**
- Consumes: `TrackedObject`, `FlaggedIncident` (domain); `PROXIMITY_THRESHOLD_PIXELS`, `DURATION_THRESHOLD_SECONDS` (already defined)
- Produces: a new class `UnattendedBackpackDetector(proximity_threshold_pixels: float = PROXIMITY_THRESHOLD_PIXELS, duration_threshold_seconds: float = DURATION_THRESHOLD_SECONDS, fps: float = 30.0)` implementing `IncidentDetector`'s `check(backpack, people) -> FlaggedIncident | None`; `centroid_distance(a: TrackedObject, b: TrackedObject) -> float`. Consumed by Task 5 only through fakes.

- [ ] **Step 1: Confirm red**
  Run: `uv run pytest tests/pipeline/test_incident_detector.py -v`
  Expected: 1 PASS (signature test), 1 FAIL (`centroid_distance`), 6 ERROR (fixture raises)
- [ ] **Step 2: Implement `centroid_distance`**
  Euclidean distance between the two boxes' centroids: `((a.centroid[0]-b.centroid[0])**2 + (a.centroid[1]-b.centroid[1])**2) ** 0.5`, reading each via `tracked_object.representative_crop.bounding_box.centroid` (implement `BoundingBox.centroid` too, in `domain.py`, if not already done — it's currently also a `NotImplementedError` stub: `((x1+x2)/2, (y1+y2)/2)`).
- [ ] **Step 3: Implement `UnattendedBackpackDetector`**
  Keep a `dict[str, float]` mapping backpack `track_id` to the frame-seconds (`frame_index / self._fps`, reading `frame_index` off `backpack.representative_crop.frame_index`) when its current unattended streak began, absent if currently attended. On each `check` call: if any person's `centroid_distance` to the backpack is `<= self._proximity_threshold_pixels` (inclusive — see `GLOSSARY.md`: Proximity Threshold), clear this `track_id`'s entry and return `None`. Otherwise, set the entry on first becoming unattended (don't overwrite an existing start time), compute `elapsed = current_time - start_time`, and return a `FlaggedIncident(incident_id=<any stable, unique value — e.g. f"{backpack.track_id}-{frame_index}">, backpack_tracked_object=backpack, flagged_at=<a datetime; the test doesn't assert its value>, duration_threshold_seconds=self._duration_threshold_seconds)` if `elapsed > self._duration_threshold_seconds`, else `None`.
- [ ] **Step 4: Replace the `detector` fixture**
  In `tests/pipeline/test_incident_detector.py`, change `raise NotImplementedError(...)` to `return UnattendedBackpackDetector()`.
- [ ] **Step 5: Confirm green**
  Run: `uv run pytest tests/pipeline/test_incident_detector.py -v` → 8 PASS
- [ ] **Step 6: Local gate**
- [ ] **Step 7: Commit**
  `git add src/sentryline/pipeline/incident_detector.py src/sentryline/domain.py tests/pipeline/test_incident_detector.py`
  `git commit -m "chore(pipeline): implement Incident Detector with explicit fps"`

---

### Task 5: Pipeline.run (outer loop)

**Files:**
- Modify: `src/sentryline/pipeline/__init__.py` (`Pipeline.run`)
- Test: `tests/pipeline/test_pipeline_run.py` (existing, unmodified — this file's own fakes make the call graph concrete; this task's body must match them exactly)

**Interfaces:**
- Consumes: all five Protocols already injected via `Pipeline.__init__` (`FootageSource`, `Detector`, `Tracker`, `Matcher`, `IncidentDetector`, `EventLog`) — this task depends only on their *shapes*, not on Tasks 1–4's concrete implementations (the test uses its own fakes)
- Produces: `Pipeline(...).run(camera_ids: list[str]) -> None`

- [ ] **Step 1: Confirm red**
  Run: `uv run pytest tests/pipeline/test_pipeline_run.py -v`
  Expected: 6 FAIL
- [ ] **Step 2: Implement `Pipeline.run`**
  For each `camera_id` in `camera_ids`: iterate `self._footage_source.frames(camera_id)`, and for every yielded frame call `self._detector.detect(frame)` then `self._tracker.track(camera_id, detections)` — once per frame, matching ByteTrack's real incremental-update model. After that camera's frame loop ends, take the *last* call's returned list as the camera's final Tracked Objects for this run: write every `backpack`-class one to `self._event_log.write_tracked_object(...)`; keep both classes in memory, grouped by camera. Once every camera is processed, combine all cameras' `backpack` Tracked Objects into one list and call `self._matcher.match(...)` once with it (cross-camera matching needs every camera's backpacks in the same call); write every returned `ConfirmedMatch` via `write_confirmed_match`. Then, for each camera's `backpack` Tracked Objects, call `self._incident_detector.check(backpack, people)` once per backpack, where `people` is only that same camera's in-memory `person` Tracked Objects; write every non-`None` result via `write_flagged_incident`.
- [ ] **Step 3: Confirm green**
  Run: `uv run pytest tests/pipeline/test_pipeline_run.py -v` → 6 PASS
- [ ] **Step 4: Local gate**, plus full `uv run pytest tests/pipeline -q` → all 25 pipeline tests green
- [ ] **Step 5: Commit**
  `git commit -m "chore(pipeline): implement Pipeline.run orchestration"`
