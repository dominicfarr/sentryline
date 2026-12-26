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

```
                    ┌─────────────────────┐
                    │      Operator        │
                    │   (reviews, confirms, │
                    │  investigates events) │
                    └──────────┬───────────┘
                               │ uses
                               ▼
                    ┌─────────────────────┐
         reads      │                     │   requests a
    ┌───────────────┤     Sentryline      ├──────────────┐
    │  recorded      │  (the one system,   │   drafted     │
    │  clips         │   no internals      │   narrative   │
    ▼  shown here)   │   shown here)       │               ▼
┌─────────────┐      └─────────────────────┘      ┌─────────────────┐
│   Camera     │                                   │   Claude API     │
│   Footage    │                                   │  (Anthropic)     │
│ (stands in   │                                   │  external system │
│  for VMS/    │                                   └─────────────────┘
│  camera      │
│  infra)      │
└─────────────┘
```
