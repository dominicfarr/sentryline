"""Sentryline: discussion-only interface skeleton.

Mirrors docs/c4/level-3-pipeline.md, docs/c4/level-3-report-generator.md, and
docs/c4/level-3-operator-dashboard.md. No detection, tracking, matching, or
LLM logic is implemented here — every method on a concrete adapter raises
NotImplementedError. This exists to make the approved Level 3 interfaces
concrete enough to write TDD/BDD tests against, not to run.
"""
