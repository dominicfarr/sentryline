# Talking points: regulatory / industry risk (not legal advice)

Two risks worth having ready for any conversation about this space. Both
map directly onto design choices already made in docs/architecture.md.

## 1. Biometric / facial recognition is a different, stricter legal regime

If "tracking" ever extends from objects to *people* via face or gait
recognition, it triggers a much stricter set of rules: BIPA (Illinois),
GDPR special-category data, EU AI Act high-risk/banned-use classification,
and various city/state bans on facial recognition for policing-adjacent
use.

**Ready answer:** "I deliberately scoped this to object re-identification,
not biometric identification of people — that line needs to be explicit
and auditable in any real system, because it's the difference between a
reasonable PoC and a legal liability." This is also the actual reason the
PoC tracks a backpack, not a face.

## 2. Retention and evidentiary reliability of AI-generated reports

how long footage and derived data can legally be
retained (varies by jurisdiction), and whether an LLM-written incident
report that mischaracterizes an event becomes a liability if relied on
(HR, insurance, court).

**Ready answer:** "That's why I built in a human-confirm step
before anything is marked final — the report is a draft an operator signs
off on, not an autonomous record."
