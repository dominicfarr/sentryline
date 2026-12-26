# Sentryline — architecture (draft)

Status: design in progress, not yet approved for implementation.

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
- Cross-camera matching via CLIP similarity, one object class (backpack,
  standing in for "item of interest" — explicitly not a weapon)
- One shared event log (SQLite or JSON)
- LLM-drafted incident report with a human-confirm step before it's final
- Timeline / before-after view
- Streamlit app, 3 tabs over the one pipeline

**Out of scope, on purpose**
- Weapon detection
- Live/streaming video (we process recorded clips)
- More than 2 cameras
- More than one tracked object class
- A trained re-identification model (CLIP similarity is a generalist
  stand-in, not a production re-id model — say so if asked)
- Performance/scaling work
- Auth, multi-tenant, tamper-proof audit logging
- VMS integrations
- Any biometric or facial recognition — object re-id only, by design (see
  docs/risks.md)

## Known limitation, stated honestly

CLIP-based cross-camera matching is a generalist image-similarity model
doing a job it wasn't specifically trained for. It should work reasonably
well in a controlled demo (one backpack, decent lighting) but would
produce more false matches at real-world scale with many similar-looking
bags and no camera-topology constraints. A production system would use an
embedding model trained specifically for re-identification, likely
combined with known camera layout/timing constraints.
