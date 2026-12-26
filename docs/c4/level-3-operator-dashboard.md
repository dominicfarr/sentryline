# C4 Level 3 — Operator Dashboard (Component)

Status: draft, written up for review — not yet final.

One level in from Level 2: the components inside the Operator Dashboard
container. The Event Log, Report Generator, and Camera Footage are shown
for context, exactly as they appear at Level 2 — nothing about them
changes here.

## Components

- **Automated Event Reporting Tab**: reads Flagged Incidents and any
  existing report from the Event Log, triggers Report Generator on
  demand, renders the editable narrative and fact table, and writes
  Operator Confirmation back to the Event Log.
- **Cross-Camera Object Tracking Tab**: read-only. Reads Tracked Objects
  (both cameras) and Confirmed Matches from the Event Log.
- **Incident Timeline Reconstruction Tab**: read-only. Reads the events
  before and after a Flagged Incident from the Event Log.
- **Clip Player**: shared by the two read-only tabs, since both need to
  show the actual footage, not just data. Plays back the two camera
  files directly.

## A choice worth naming: Clip Player skips the Footage Source seam

Footage Source exists to feed frames into detection and tracking — a
different job from serving a video file to a browser widget so a human
can watch it. Clip Player reads the Camera Footage files directly rather
than going through that seam. Forcing both concerns through one
abstraction would couple them for no real benefit; recognizing when *not*
to reuse a seam is as much a design decision as building one.

## Diagram

```mermaid
flowchart TD
    Operator["Operator"]:::person
    EventLog[("Event Log")]:::datastore
    ReportGen["Report Generator"]:::container
    CameraFootage["Camera Footage"]:::external

    subgraph OperatorDashboard["Operator Dashboard"]
        ReportingTab["Automated Event Reporting Tab"]:::component
        TrackingTab["Cross-Camera Object Tracking Tab"]:::component
        TimelineTab["Incident Timeline Reconstruction Tab"]:::component
        ClipPlayer["Clip Player"]:::component
    end

    Operator -->|opens Reporting tab| ReportingTab
    Operator -->|opens Tracking tab| TrackingTab
    Operator -->|opens Timeline tab| TimelineTab

    ReportingTab -->|reads Flagged Incidents,<br/>existing reports| EventLog
    ReportingTab -->|requests narrative,<br/>on demand| ReportGen
    ReportingTab -->|writes Operator Confirmation| EventLog

    TrackingTab -->|reads Tracked Objects,<br/>Confirmed Matches| EventLog
    TrackingTab -->|plays matched footage| ClipPlayer

    TimelineTab -->|reads events before<br/>and after an incident| EventLog
    TimelineTab -->|plays footage around<br/>the incident| ClipPlayer

    ClipPlayer -->|reads clip files directly,<br/>for playback only| CameraFootage

    classDef person fill:#08427b,color:#fff,stroke:#052e56
    classDef component fill:#85bbf0,color:#000,stroke:#5d82a8
    classDef container fill:#1168bd,color:#fff,stroke:#0b4884
    classDef datastore fill:#438dd5,color:#fff,stroke:#2d6da3
    classDef external fill:#999999,color:#fff,stroke:#6b6b6b
```
