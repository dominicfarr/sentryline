# C4 Level 1 — System Context

The widest zoom level: Sentryline as one box, who uses it, and what other
systems it talks to. No internal modules — that's Level 2 (Container).

- **Person — Operator**: the one actor. Uses the Operator Dashboard to
  review and confirm Automated Event Reports, and to investigate via
  Cross-Camera Object Tracking and Incident Timeline Reconstruction.
- **Software System — Sentryline**: detects, tracks, matches, and reports
  on incidents from camera footage.
- **External system — Camera Footage**: the two recorded clips Sentryline
  reads. Stands in for what a real deployment would call "existing VMS/
  camera infrastructure" — Sentryline doesn't own or control where footage
  comes from.
- **External system — Ollama (qwen3:8b)**: a local LLM server, used to
  draft the incident narrative. Runs on the same machine as Sentryline but
  is still an external system in C4 terms — a separately-running service
  with its own lifecycle, not code Sentryline owns.

```mermaid
flowchart TD
    Operator["Operator<br/>reviews, confirms,<br/>investigates events"]:::person
    Sentryline["Sentryline<br/>detects, tracks, matches,<br/>and reports on incidents"]:::system
    CameraFootage["Camera Footage<br/>stands in for VMS/<br/>camera infrastructure"]:::external
    Ollama["Ollama (qwen3:8b)<br/>local LLM, external system"]:::external

    Operator -->|uses| Sentryline
    Sentryline -->|reads recorded clips| CameraFootage
    Sentryline -->|requests a drafted narrative| Ollama

    classDef person fill:#08427b,color:#fff,stroke:#052e56
    classDef system fill:#1168bd,color:#fff,stroke:#0b4884
    classDef external fill:#999999,color:#fff,stroke:#6b6b6b
```
