# Sentryline — architecture (draft)

Status: approved for implementation (Level 3 component designs for
Pipeline, Report Generator, and Operator Dashboard) as of 2026-12-26.

## What this is

A personal project applying pretrained computer-vision models and an LLM to
build a small, auditable, multi-camera incident-intelligence pipeline —
exploring how this class of physical-security-AI product gets built under
the hood.

## The three capabilities (generic naming)

- **Automated Event Reporting** — a human-confirmed, auditable narrative
  report generated from the event log.
- **Cross-Camera Object Tracking** — following a tracked object across more
  than one camera's field of view.
- **Incident Timeline Reconstruction** — reconstructing the full sequence
  of events around a flagged moment, before and after.

All three are views over one shared pipeline and one shared event log, not
three separate builds.

## Pipeline

```
 CAMERA 1 clip          CAMERA 2 clip
      │                       │
      ▼                       ▼
  [YOLO: detect]         [YOLO: detect]
      │                       │
      ▼                       ▼
 [ByteTrack: ID]        [ByteTrack: ID]      ← per-camera only
      │                       │
      └───────────┬───────────┘
                   ▼
      [CLIP: match crops across cameras]     ← the "real engine":
                   │                           this is the one piece
                   ▼                           that makes cross-camera
          [ EVENT LOG ]                        tracking actually real,
          (SQLite/JSON,                        not scripted
           one shared store)
                   │
     ┌─────────────┼─────────────┐
     ▼             ▼             ▼
[Automated   [Cross-Camera  [Incident Timeline
 Event        Object          Reconstruction]
 Reporting]   Tracking view]  reads the
 Ollama       reads the       event log
 (qwen3:8b)   event log
 + human
 confirm
     └─────────────┴─────────────┘
                   ▼
         Streamlit app, 3 tabs
```

## Term glossary (plain language)

- **Pretrained YOLO** — an object-detection model already trained by
  someone else on a large labeled dataset (COCO: person, backpack,
  handbag, suitcase, etc.). We download and run it; we train nothing.
- **ByteTrack** — stitches detections across frames of the *same* camera
  into one persistent ID, so "backpack seen here, here, here" becomes
  "Backpack #7."
- **CLIP image embeddings** — a model that turns an image (or a cropped
  region) into a numeric fingerprint where visually similar images get
  similar fingerprints. Used to answer "does this backpack look like that
  backpack?" across cameras.
- **Detected crop** — the small cut-out image of just the detected object
  (e.g. the backpack), not the whole frame. That crop is what gets fed to
  CLIP.

## Scope

**In scope**
- 2 self-filmed video clips, two camera angles
- Pretrained detection (no training)
- Per-camera tracking
- Cross-camera matching via CLIP similarity, one object class persisted
  and matched (backpack, standing in for "item of interest" — explicitly
  not a weapon). `person` is also detected and tracked, but only
  transiently, to judge proximity for the Flagged Incident rule — never
  persisted, never matched across cameras (see
  `docs/c4/level-3-pipeline.md`)
- One shared event log (SQLite or JSON)
- LLM-drafted incident report with a human-confirm step before it's final
- Timeline / before-after view
- Streamlit app, 3 tabs over the one pipeline

**Out of scope, on purpose**
- Weapon detection
- Live/streaming video (we process recorded clips)
- More than 2 cameras
- More than one object class persisted or matched across cameras
- A trained re-identification model (CLIP similarity is a generalist
  stand-in, not a production re-id model — say so if asked)
- Performance/scaling work
- Auth, multi-tenant, tamper-proof audit logging
- VMS integrations
- Any biometric or facial recognition — object re-id only, by design (see
  docs/risks.md)

## Future direction: this isn't the only shape

Report generation here is on-demand and synchronous: the Operator asks,
the Report Generator asks Ollama, done. That's a deliberate choice for
this PoC's time and scope — it's one point in a much larger space of more
automated, more "intelligent" architectures, not the one true next step.
A few other shapes in that space, as examples rather than a plan:

- **Event-driven, agent-exposed**: a watcher polls the Event Log for
  pending incidents and exposes them over MCP, so an agent notices and
  drafts work rather than waiting to be asked.
- **Self-checking generation**: the drafting step verifies its own output
  against the Event Log before it ever reaches a human — the system
  decides what's trustworthy enough to surface, not just what to narrate.
- **Agentic, tool-using drafting**: instead of a fixed prompt built in
  advance, the model queries the Event Log itself for whatever context it
  decides it needs while drafting, rather than being handed everything
  up front.

None of these are built or committed to — they're here so "what would you
do with more time" has real, specific answers instead of a wave at
"more AI."

## Known limitation, stated honestly

CLIP-based cross-camera matching is a generalist image-similarity model
doing a job it wasn't specifically trained for. It should work reasonably
well in a controlled demo (one backpack, decent lighting) but would
produce more false matches at real-world scale with many similar-looking
bags and no camera-topology constraints. A production system would use an
embedding model trained specifically for re-identification, likely
combined with known camera layout/timing constraints.

## Design decisions closing the review (2026-12-26)

Four questions were still open across the Level 3 component docs; each
is now resolved, with detail in the relevant doc:

- **Proximity measurement** (Incident Detector): pixel centroid-to-
  centroid distance between a backpack and a person Tracked Object, in
  the same camera frame. See `docs/c4/level-3-pipeline.md` and
  `GLOSSARY.md`'s Proximity Threshold entry.
- **Report regeneration** (Report Generator): overwrite-only, no draft
  version history. See `docs/c4/level-3-report-generator.md`.
- **Narrative audit trail** (Operator Dashboard): the original Ollama-
  drafted narrative and the operator-confirmed narrative are both
  retained, as separate fields. See
  `docs/c4/level-3-operator-dashboard.md`.
- **LLM failure handling** (Report Generator): an explicit "Generation
  Failed" status is written to the Event Log rather than the request
  silently vanishing. See `docs/c4/level-3-report-generator.md`.
