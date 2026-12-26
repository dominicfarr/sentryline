Read first: `PLAN.md`, `GLOSSARY.md`, `docs/adr/`, `docs/DEVELOPMENT.md` (the development practices: every standard as settled scope, and the tickets each trigger implies, such as choosing a stack), and `CONTRIBUTING.md`.

## Agent skills

### Issue tracker

Issues are tracked in GitHub Issues (via `gh`). See `docs/agents/issue-tracker.md`.

### Triage labels

Default vocabulary: needs-triage, needs-info, ready-for-agent, ready-for-human, wontfix. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: one `GLOSSARY.md` and `docs/adr/` at the repo root. See `docs/agents/domain.md`.

# Sentryline — ground rules

This is a public personal project. Read docs/architecture.md and
docs/risks.md before making changes.

- No company name, logo, or verbatim marketing copy anywhere in this repo
  — code, docs, comments, commit messages, branch names. This project is
  not affiliated with, built for, or modeled on any specific company's
  unreleased product.
- No weapon detection, no biometric/facial recognition, no live video
  ingestion. Object re-identification only (see docs/architecture.md
  scope section) — do not expand scope without updating that doc first.
- Design is still in progress as of 2026-12-26: a few more rounds of
  design discussion happen before any implementation code is written.
  Don't start coding the pipeline until the design doc is explicitly
  approved.
