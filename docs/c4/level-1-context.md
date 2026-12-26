# C4 Level 1 — System Context

The widest zoom level: Sentryline as one box, who uses it, and what other
systems it talks to. No internal modules — that's Level 2 (Container).

- **Person — Operator**: the one actor. Uses the Operator Dashboard to
  review and confirm Automated Event Reports, and to investigate via
  Cross-Camera Object Tracking and Incident Timeline Reconstruction.
- **Software System — Sentryline**: the system itself, no internals shown.
- **External system — Camera Footage**: the two recorded clips Sentryline
  reads. Stands in for what a real deployment would call "existing VMS/
  camera infrastructure" — Sentryline doesn't own or control where footage
  comes from.
- **External system — Claude API**: the only other system Sentryline talks
  to, used to draft the incident narrative.

```mermaid
flowchart TD
    Operator["Operator<br/>reviews, confirms,<br/>investigates events"]:::person
    Sentryline["Sentryline<br/>the one system,<br/>no internals shown"]:::system
    CameraFootage["Camera Footage<br/>stands in for VMS/<br/>camera infrastructure"]:::external
    ClaudeAPI["Claude API (Anthropic)<br/>external system"]:::external

    Operator -->|uses| Sentryline
    Sentryline -->|reads recorded clips| CameraFootage
    Sentryline -->|requests a drafted narrative| ClaudeAPI

    classDef person fill:#08427b,color:#fff,stroke:#052e56
    classDef system fill:#1168bd,color:#fff,stroke:#0b4884
    classDef external fill:#999999,color:#fff,stroke:#6b6b6b
```
