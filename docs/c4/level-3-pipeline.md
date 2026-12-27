# C4 Level 3 — Pipeline (Component)

Status: approved — design review closed 2026-12-26.

One level in from Level 2: the components inside the Pipeline container.
Camera Footage and the Event Log are shown for context, exactly as they
appear at Level 2 — nothing about them changes here.

## Components

- **Footage Source (Recorded Clip Adapter)**: the seam from Level 2,
  named concretely. Yields frames per camera.
- **Detector**: pretrained YOLO. Frame in, detections out — boxes, class,
  confidence. Runs on both `person` and `backpack` classes; both are
  already in the pretrained model, so detecting `person` costs nothing
  extra.
- **Tracker**: ByteTrack, per camera. Detections in, Tracked Objects out,
  each carrying a representative Detected Crop. Tracks both classes.
- **Matcher**: CLIP similarity. Compares **backpack** Tracked Objects
  across the two cameras only → Confirmed Matches.
- **Incident Detector**: applies the Flagged Incident rule. Watches a
  backpack Tracked Object and any `person` Tracked Objects in the same
  camera; flags when no person's bounding-box centroid stays at or below
  the Proximity Threshold (pixel distance between centroids, same frame,
  inclusive — see `GLOSSARY.md`) for longer than the duration threshold.

## Important: `person` detection is transient, never persisted

`docs/architecture.md`'s scope said "one tracked object class," which
reads as if only `backpack` is ever detected. That's not quite right: the
Flagged Incident rule needs to know where people are, so `person` is
detected and tracked too. The actual boundary is narrower and more
deliberate than "one class only": **only `backpack` Tracked Objects are
persisted to the Event Log or matched across cameras.** `person` Tracked
Objects exist only in memory, for the one run, used solely to judge
proximity — never logged, never identified, never matched across
cameras. This sharpens, rather than contradicts, the no-biometrics stance
in `docs/risks.md`: people are detected transiently to judge "is this
unattended," never tracked or identified as individuals.

## Design decision closing this review: proximity metric

"Proximity" needed a concrete definition before this design could be
marked approved. Chosen: **pixel centroid-to-centroid distance** between
a backpack Tracked Object's and a person Tracked Object's bounding boxes,
in the same camera frame, under a fixed Proximity Threshold (see
`GLOSSARY.md`). Rejected: bounding-box overlap / expanded-zone, which is
more robust to camera distance and scale but adds a tuning parameter this
PoC doesn't need. This is a pixel-space measurement, not a real-world
distance — consistent with the generalist, non-topology-aware approach
already documented as a known limitation in `docs/architecture.md`.

## Diagram

```mermaid
flowchart TD
    CameraFootage["Camera Footage"]:::external
    EventLog[("Event Log")]:::datastore

    subgraph Pipeline
        Footage["Footage Source<br/>(Recorded Clip Adapter)"]:::component
        Detector["Detector<br/>(YOLO: person, backpack)"]:::component
        Tracker["Tracker<br/>(ByteTrack, per camera)"]:::component
        Matcher["Matcher<br/>(CLIP, backpack only)"]:::component
        Incident["Incident Detector<br/>(unattended-object rule)"]:::component
    end

    CameraFootage --> Footage
    Footage -->|frames, per camera| Detector
    Detector -->|detections, per frame| Tracker
    Tracker -->|backpack Tracked Objects<br/>+ crops| Matcher
    Tracker -->|person Tracked Objects,<br/>in-memory only| Incident
    Tracker -->|backpack Tracked Objects,<br/>in-memory| Incident
    Tracker -->|writes backpack<br/>Tracked Objects| EventLog
    Matcher -->|writes Confirmed Matches| EventLog
    Incident -->|writes Flagged Incidents| EventLog

    classDef component fill:#85bbf0,color:#000,stroke:#5d82a8
    classDef datastore fill:#438dd5,color:#fff,stroke:#2d6da3
    classDef external fill:#999999,color:#fff,stroke:#6b6b6b
```
