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
person within the Proximity Threshold for longer than the configured
duration threshold (target 15s, tunable). Produces an Automated Event
Report and unlocks Incident Timeline Reconstruction for that moment.
_Avoid_: Alert, event (an "event" is any logged occurrence; a Flagged
Incident is specifically one that crossed the unattended-object threshold)

**Proximity Threshold**:
The pixel distance between a backpack Tracked Object's and a person
Tracked Object's bounding-box centroids, in the same camera frame. A
distance at or below this threshold (`distance <= threshold`, inclusive)
counts as attending the backpack; a distance above it does not. A
pixel-space measurement, not a real-world distance — see the known
limitation in `docs/architecture.md`. The Incident Detector compares it
on every frame; crossing it starts or resets the duration-threshold clock
behind Flagged Incident.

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

**Detector**:
The Pipeline component wrapping pretrained YOLO. Turns a frame into
detections (box, class, confidence). Runs on both `person` and `backpack`
classes, since detecting `person` costs nothing extra on a pretrained
model.

**Tracker**:
The Pipeline component wrapping ByteTrack. Turns one camera's stream of
detections into Tracked Objects, each carrying a representative Detected
Crop. Tracks both classes; only `backpack` Tracked Objects go on to be
persisted or matched.

**Matcher**:
The Pipeline component wrapping CLIP similarity. Compares `backpack`
Tracked Objects across cameras and produces Confirmed Matches. Never
compares `person` Tracked Objects — see Incident Detector.

**Incident Detector**:
The Pipeline component that applies the Flagged Incident rule: watches a
`backpack` Tracked Object against any `person` Tracked Objects in the same
camera, and flags it once no person has stayed within the proximity
threshold for longer than the duration threshold. `person` Tracked
Objects it uses exist only in memory for this purpose — never persisted,
never identified, never matched across cameras.

**Report Generator**:
The Sentryline component that *requests* a drafted narrative — distinct
from Ollama, which *generates* it. Triggered on demand by the Operator
Dashboard, not automatically by the Pipeline: nothing is drafted until an
Operator asks for it. Builds a prompt from a Flagged Incident's facts,
sends it to Ollama, and writes the returned text back as a draft report.
Internally: Incident Fact Reader, Narrative Generator, Draft Writer.

**Incident Fact Reader**:
The Report Generator component that reads a Flagged Incident's full
context from the Event Log — the incident, its backpack Tracked
Object(s), the Confirmed Match, and the Detected Crop thumbnails.

**Narrative Generator**:
The seam between Report Generator and whatever drafts the narrative. This
project implements only an Ollama Client adapter (qwen3:8b) behind it —
same seam-plus-adapter shape as Footage Source/Recorded Clip Adapter in
Pipeline.
_Avoid_: "the Ollama call" — name the seam, not today's adapter

**Automated Event Report**:
The record produced for a Flagged Incident: a fact table (flag time,
camera labels, similarity score, crop thumbnails) plus narrative text.
Holds the original narrative Draft Writer wrote from Ollama's output,
unedited and kept for audit, and — once written — a separate confirmed
narrative, which may differ if the Operator edited it before confirming.
Unconfirmed until Operator Confirmation exists.
_Avoid_: "the report" once both narrative fields exist — say "original
narrative" or "confirmed narrative" when the distinction matters.

**Draft Writer**:
The Report Generator component that assembles the fact table and the
narrative text into the draft Automated Event Report, and writes it to
the Event Log as unconfirmed — overwriting any existing draft for that
incident (no version history). Writes Generation Failed instead of a
narrative, if the Narrative Generator's call fails.

**Generation Failed**:
The status Draft Writer writes to the Event Log in place of a narrative,
when the Narrative Generator's call to Ollama fails or times out.
Distinct from no report having been requested yet — the Automated Event
Reporting Tab renders this as retryable, not as an empty state.

**Operator Confirmation**:
The human sign-off step before an Automated Event Report counts as final —
mirrors the real product's "operator-confirmed" claim. An unconfirmed
report is a draft. Writing it also writes the confirmed narrative — the
Operator's (possibly edited) text — as its own field, leaving Draft
Writer's original narrative untouched. Lives only in the Automated Event
Reporting tab of the Operator Dashboard; the other two tabs are read-only.

**Operator Dashboard**:
The Streamlit app as a whole — the three tabs (Automated Event Reporting,
Cross-Camera Object Tracking, Incident Timeline Reconstruction), all
reading from the Event Log. Only one of its three tabs includes an
Operator Confirmation step; don't call the whole dashboard "the
verification step."
_Avoid_: "the Streamlit app" alone — name it by what it's for, not what
it's built with

**Automated Event Reporting Tab**:
The Operator Dashboard component for the Automated Event Reporting
capability: reads Flagged Incidents and any existing report, triggers
Report Generator on demand, renders the editable narrative and fact
table (including a retryable Generation Failed state), and writes
Operator Confirmation.

**Cross-Camera Object Tracking Tab**:
The Operator Dashboard component for the Cross-Camera Object Tracking
capability. Read-only: reads Tracked Objects and Confirmed Matches.

**Incident Timeline Reconstruction Tab**:
The Operator Dashboard component for the Incident Timeline
Reconstruction capability. Read-only: reads the events before and after
a Flagged Incident.

**Clip Player**:
The Operator Dashboard component shared by the two read-only tabs, for
playing back the camera footage itself. Reads Camera Footage files
directly — deliberately not through the Footage Source seam, since
playback for a human and feeding frames to detection are different
concerns.
