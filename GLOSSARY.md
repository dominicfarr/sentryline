# Sentryline

A small, auditable, multi-camera incident-intelligence pipeline: detect an
object, track it per camera, match it across cameras, and turn the result
into a human-confirmed report.

## Language

**Tracked Object**:
A single object followed across consecutive frames of one camera, given a
persistent ID (via ByteTrack). Scoped to one camera only.
_Avoid_: Track (ambiguous with Confirmed Match — always say which one)

**Confirmed Match**:
A link between two Tracked Objects in different cameras' footage, judged
the same physical object because their crops' CLIP similarity clears the
threshold (≥ 0.85) within the time window (≤ 60s). This is what "Cross-
Camera Object Tracking" actually means.
_Avoid_: Cross-camera track, re-identification (reserve "re-identification"
for the general technique; "Confirmed Match" is this project's outcome)

**Candidate Match**:
A pair of Tracked Objects compared across cameras that did not clear the
Confirmed Match bar (similarity or time window failed). Not surfaced as a
match anywhere in the product.

**Flagged Incident**:
The trigger for everything downstream: a Tracked Object (backpack) with no
person within proximity for longer than the configured duration threshold
(target 15s, tunable). Produces an Automated Event Report and unlocks
Incident Timeline Reconstruction for that moment.
_Avoid_: Alert, event (an "event" is any logged occurrence; a Flagged
Incident is specifically one that crossed the unattended-object threshold)

**Detected Crop**:
The cropped region of a single frame containing one detection (e.g. one
backpack), as opposed to the full frame. What gets fed to CLIP for
matching.

**Event Log**:
The single SQLite store every Tracked Object, Confirmed Match, and Flagged
Incident is written to. The one shared source every view (report, tracking
view, timeline) reads from.

**Footage Source**:
The seam between the Pipeline and wherever camera footage comes from. This
project implements only a Recorded Clip adapter behind it; a production
deployment would add a live-feed adapter behind the same seam without
changing anything else.
_Avoid_: "reads the video files" — name the seam, not today's adapter

**Pipeline**:
The batch process that ingests footage through the Footage Source, runs
detection, tracking, and matching, and writes the results to the Event
Log. Runs once per demo; there is no live/continuous loop.

**Report Generator**:
The Sentryline component that *requests* a drafted narrative — distinct
from Ollama, which *generates* it. Triggered on demand by the Operator
Dashboard, not automatically by the Pipeline: nothing is drafted until an
Operator asks for it. Builds a prompt from a Flagged Incident's facts,
sends it to Ollama, and writes the returned text back as a draft report.

**Operator Confirmation**:
The human sign-off step before an Automated Event Report counts as final —
mirrors the real product's "operator-confirmed" claim. An unconfirmed
report is a draft. Lives only in the Automated Event Reporting tab of the
Operator Dashboard; the other two tabs are read-only.

**Operator Dashboard**:
The Streamlit app as a whole — the three tabs (Automated Event Reporting,
Cross-Camera Object Tracking, Incident Timeline Reconstruction), all
reading from the Event Log. Only one of its three tabs includes an
Operator Confirmation step; don't call the whole dashboard "the
verification step."
_Avoid_: "the Streamlit app" alone — name it by what it's for, not what
it's built with
