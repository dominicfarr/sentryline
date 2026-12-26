# C4 Level 2 — Container

One level in from Level 1: Sentryline's major internal divisions —
Pipeline, Report Generator, Event Log, Operator Dashboard — and the two
external systems from Level 1, now shown as the specific seams Sentryline
talks to them through.

- **Pipeline**: the batch process. Ingests footage through the **Footage
  Source** seam, runs detection/tracking/matching, writes Tracked Objects,
  Confirmed Matches, and Flagged Incidents to the Event Log. Runs once per
  demo, not continuously — there is no live loop.
- **Footage Source**: the seam between Pipeline and wherever footage comes
  from. This PoC implements only a **Recorded Clip adapter** (reads the two
  self-filmed files). A production deployment would add a live-feed
  adapter behind the same seam, without changing anything else — see
  `docs/adr/0003-footage-source-seam.md`.
- **Report Generator**: requests the narrative, as distinct from Ollama,
  which generates it. Triggered on-demand by the Operator Dashboard (not
  automatically by the Pipeline) — nothing is drafted until an Operator
  opens that Flagged Incident and asks for it. Builds a prompt from the
  incident's facts in the Event Log, sends it to Ollama, writes the
  returned text back as a draft report.
- **Event Log**: the one shared SQLite store every container reads from or
  writes to.
- **Operator Dashboard**: the Streamlit app, three tabs. Reads the Event
  Log for all three views, triggers the Report Generator on demand, and
  writes Operator Confirmation back to the Event Log.

```mermaid
flowchart TD
    Operator["Operator"]:::person
    Dashboard["Operator Dashboard<br/>(Streamlit, 3 tabs)"]:::container
    Pipeline["Pipeline<br/>(batch: detect, track, match)"]:::container
    ReportGen["Report Generator<br/>(builds prompt, requests narrative)"]:::container
    EventLog[("Event Log<br/>(SQLite)")]:::datastore
    CameraFootage["Camera Footage<br/>(Footage Source seam —<br/>recorded-clip adapter today)"]:::external
    Ollama["Ollama (qwen3:8b)<br/>external system"]:::external

    Operator -->|uses| Dashboard
    Pipeline -->|ingests footage| CameraFootage
    Pipeline -->|writes Tracked Objects,<br/>Confirmed Matches,<br/>Flagged Incidents| EventLog
    Dashboard -->|requests narrative<br/>for a Flagged Incident,<br/>on demand| ReportGen
    ReportGen -->|reads Flagged Incident facts| EventLog
    ReportGen -->|sends prompt: requests narrative| Ollama
    Ollama -->|returns drafted narrative| ReportGen
    ReportGen -->|writes draft report| EventLog
    Dashboard -->|reads all three tabs| EventLog
    Dashboard -->|writes Operator Confirmation| EventLog

    classDef person fill:#08427b,color:#fff,stroke:#052e56
    classDef container fill:#1168bd,color:#fff,stroke:#0b4884
    classDef datastore fill:#438dd5,color:#fff,stroke:#2d6da3
    classDef external fill:#999999,color:#fff,stroke:#6b6b6b
```
