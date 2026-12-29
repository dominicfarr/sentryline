# sentryline

[![CI](https://github.com/dominicfarr/sentryline/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/dominicfarr/sentryline/actions/workflows/ci.yml)
[![Quality Gate Status](https://sonarcloud.io/api/project_badges/measure?project=dominicfarr_sentryline&metric=alert_status)](https://sonarcloud.io/summary/new_code?id=dominicfarr_sentryline)
[![Maintainability Rating](https://sonarcloud.io/api/project_badges/measure?project=dominicfarr_sentryline&metric=sqale_rating)](https://sonarcloud.io/summary/new_code?id=dominicfarr_sentryline)
[![Security Rating](https://sonarcloud.io/api/project_badges/measure?project=dominicfarr_sentryline&metric=security_rating)](https://sonarcloud.io/summary/new_code?id=dominicfarr_sentryline)


<details>
    <summary>First time? Development setup</summary>

**Once per machine.** These install for your user, so you don't need a venv:

- [uv](https://docs.astral.sh/uv/)
- pre-commit: `uv tool install pre-commit==4.7.0` (the version CI uses; bump both together)
- shellcheck: `brew install shellcheck`, or `uv tool install shellcheck-py`

**Once per clone.** Git doesn't copy hooks when you clone, so run this in each new clone:

```sh
pre-commit install --install-hooks
```

This installs the hooks for both the `pre-commit` and `commit-msg` stages.

See [CONTRIBUTING.md](CONTRIBUTING.md) for the workflow and the commit message format, and [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) for the development practices.
</details>

<details>
    <summary>What is this</summary>



A small, auditable, multi-camera incident-intelligence pipeline built on pretrained computer-vision models and an LLM — exploring how this class of physical-security-AI product gets built under the hood.



This is a proof of concept, not a product: a way to learn where systems like this get hard, by building one.

The scenario it's built around: someone carries a backpack into camera 1's view, walks off, and the backpack is left alone in camera 2's view. The pipeline flags it once nobody's near it — that's the trigger, on its own. Separately, it works out where else the backpack has been seen, stitching the handoff back to camera 1 so the report can say who had it last, not just that it was abandoned.

[`docs/scaling-notes.md`](docs/scaling-notes.md) takes that scenario further: what breaks as the install grows, and what it takes to run somewhere that can't phone out at all.

</details>

<details>
<summary>How it's organized</summary>

Sentryline is small on purpose, but structured the way a larger version of this system would be: as a set of C4 diagrams, one zoom level at a time, in [`docs/c4/`](docs/c4/).

**The shape of the system.** One Operator, one system, and two things it talks to outside itself: footage coming in, and a local LLM drafting narratives.

```mermaid
flowchart TD
    Operator["Operator<br/>reviews, confirms,<br/>investigates events"]:::person
    Sentryline["Sentryline<br/>detects, tracks, matches,<br/>and reports on incidents"]:::system
    CameraFootage["Camera Footage<br/>stands in for VMS/<br/>camera infrastructure"]:::external
    Ollama["Ollama (qwen3:8b)<br/>local LLM, external system"]:::external

    Operator -->|uses| Sentryline
    Sentryline -->|ingests footage| CameraFootage
    Sentryline -->|requests a drafted narrative| Ollama

    classDef person fill:#08427b,color:#fff,stroke:#052e56
    classDef system fill:#1168bd,color:#fff,stroke:#0b4884
    classDef external fill:#999999,color:#fff,stroke:#6b6b6b
```

**What's inside.** Four pieces, split cleanly by responsibility: a batch **Pipeline** turns footage into tracked, matched, and flagged events; a **Report Generator** turns one flagged event into a draft narrative, but only when an Operator asks for it; an **Event Log** is the one shared source of truth every other piece reads from or writes to; and the **Operator Dashboard** is where all of it gets reviewed, investigated, and confirmed.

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

**Zooming further in.** Pipeline, Report Generator, and the Operator Dashboard each get their own breakdown: [`docs/c4/level-3-pipeline.md`](docs/c4/level-3-pipeline.md) covers how detection, tracking, and cross-camera matching are split — including a real scope question (tracking people as well as backpacks) that only surfaced once the components got this specific — [`docs/c4/level-3-report-generator.md`](docs/c4/level-3-report-generator.md) covers how a flagged incident actually becomes a drafted, human-confirmed report, and [`docs/c4/level-3-operator-dashboard.md`](docs/c4/level-3-operator-dashboard.md) covers the three tabs and the one component they share.

See also: [`docs/architecture.md`](docs/architecture.md) for scope and known limitations, [`docs/risks.md`](docs/risks.md) for the regulatory talking points, [`GLOSSARY.md`](GLOSSARY.md) for the project's vocabulary, and [`docs/adr/`](docs/adr/) for why specific technical choices were made.
