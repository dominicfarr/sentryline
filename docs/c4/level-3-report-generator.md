# C4 Level 3 — Report Generator (Component)

Status: approved — design review closed 2026-12-26.

One level in from Level 2: the components inside the Report Generator
container. The Operator Dashboard, the Event Log, and Ollama are shown
for context, exactly as they appear at Level 2 — nothing about them
changes here.

## Components

- **Incident Fact Reader**: reads everything the report needs from the
  Event Log — the Flagged Incident itself, its backpack Tracked Object(s),
  the Confirmed Match (similarity score, time gap), and the before/after
  Detected Crop thumbnails.
- **Narrative Generator (seam) → Ollama Client (adapter)**: the seam to
  the external LLM, named the same way Pipeline names Footage Source. The
  Ollama Client adapter builds the prompt from the facts, calls Ollama,
  and returns narrative text. Swapping models later (a live option per
  `docs/adr/0002-local-llm-for-report-drafting.md`) means adding an
  adapter behind this seam, not re-architecting. On failure or timeout,
  it returns an explicit failure rather than raising past the seam — see
  Design decisions below.
- **Draft Writer**: assembles the fact table (flag time, camera labels,
  similarity score, crop thumbnails) and the narrative text into the draft
  Automated Event Report, and writes it to the Event Log as unconfirmed —
  overwriting any existing draft for that incident (no version history;
  see Design decisions below), or writing a Generation Failed status in
  place of a narrative if the Narrative Generator failed.

## Important: seam-plus-adapter is a repeated pattern

This is the second container with the same shape: a seam plus one
concrete adapter (Footage Source/Recorded Clip Adapter in Pipeline, now
Narrative Generator/Ollama Client here). That's a consistent architectural
choice across the system, not a one-off — worth being able to say plainly
if asked why this split shows up more than once.

## Design decisions closing this review

- **Regeneration is overwrite-only.** Re-triggering Report Generator for
  an incident that already has a draft replaces it; no draft version
  history is kept. Simpler, and matches this PoC's small scope. Once
  Operator Confirmation has been written (see
  `docs/c4/level-3-operator-dashboard.md`), the Reporting Tab doesn't
  expose a way to regenerate — confirmation is treated as final here.
- **LLM failures get an explicit status, not silence.** If the Ollama
  call fails or times out, the Narrative Generator surfaces that as a
  failure to Draft Writer, which writes a Generation Failed status to the
  Event Log in place of a draft narrative (see `GLOSSARY.md`). The
  Operator sees this in the Reporting Tab and can retry — distinct from
  "no report requested yet."
- **The original narrative is retained for audit, separately from the
  confirmed one.** Draft Writer writes the Ollama-drafted text as the
  Automated Event Report's immutable original narrative. If the Operator
  edits it before confirming, the edited text is written as a separate
  confirmed narrative field by the Operator Dashboard (see
  `docs/c4/level-3-operator-dashboard.md`) — the original is never
  overwritten by an edit, only replaced wholesale by a full regeneration.

## Diagram

```mermaid
flowchart TD
    Dashboard["Operator Dashboard"]:::container
    EventLog[("Event Log")]:::datastore
    Ollama["Ollama (qwen3:8b)"]:::external

    subgraph ReportGenerator["Report Generator"]
        FactReader["Incident Fact Reader"]:::component
        NarrativeGen["Narrative Generator<br/>(Ollama Client adapter)"]:::component
        DraftWriter["Draft Writer"]:::component
    end

    Dashboard -->|request: generate report<br/>for Flagged Incident X| FactReader
    FactReader -->|reads incident, Tracked Objects,<br/>Confirmed Match, crops| EventLog
    FactReader -->|facts| NarrativeGen
    FactReader -->|facts| DraftWriter
    NarrativeGen -->|prompt| Ollama
    Ollama -->|narrative text| NarrativeGen
    NarrativeGen -->|narrative text| DraftWriter
    DraftWriter -->|writes draft report| EventLog

    classDef component fill:#85bbf0,color:#000,stroke:#5d82a8
    classDef datastore fill:#438dd5,color:#fff,stroke:#2d6da3
    classDef external fill:#999999,color:#fff,stroke:#6b6b6b
    classDef container fill:#1168bd,color:#fff,stroke:#0b4884
```
