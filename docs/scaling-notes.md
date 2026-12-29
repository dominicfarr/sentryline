# Scaling notes

This project is a proof of concept, built at demo scale on purpose. These
notes take the one scenario the README describes — a backpack carried into
camera 1's view, left alone in camera 2's view, matched and flagged — and
ask what breaks as that scenario gets scaled up. Two axes: how many
cameras, and whether the deployment can reach the outside world at all.

## Camera count: 5, 10, 100, 1,000

`Matcher` (`ClipMatcher`) compares every `backpack` Tracked Object against
every other one, across all cameras, to find Confirmed Matches — see
[ADR 0001](adr/0001-clip-similarity-for-cross-camera-matching.md). That's
fine for a demo: a handful of cameras, a short clip, a few dozen tracked
objects. It doesn't stay fine.

**Why it's quadratic.** The matching loop is `for a, b in
combinations(backpacks, 2)` (`matcher.py`, line 49): every unordered pair
of backpack Tracked Objects, `n(n-1)/2` pairs for `n` backpacks, which is
`O(n²)`. The per-camera check runs after the pair is already generated, so
it skips same-camera pairs cheaply but doesn't reduce how many pairs get
generated in the first place. Concretely:

| backpack Tracked Objects (n) | pairs compared |
| --- | --- |
| 10 | 45 |
| 100 | 4,950 |
| 1,000 | 499,500 |

Double `n` and the pair count roughly quadruples. And `n` here is every
backpack Tracked Object passed into one `match()` call — in this PoC
that's bounded by one short demo clip, but in a system that runs
continuously it's "every backpack ever tracked" unless something prunes
it, which only grows over time.

**Where it hurts.** The failure mode isn't a crash: a missed match is
silent. Nothing errors when two Tracked Objects that are actually the
same backpack never get compared, or get compared too late. Recall
degrades quietly, which means it needs its own monitoring — sampling,
periodic re-scans, human spot-checks — separate from whatever already
watches for uptime or errors.

**Options, and what each one costs:**

- **Time-windowed gallery.** Only compare a new Tracked Object against
  others seen in the last N seconds, per camera, instead of the whole
  history. Bounds the cost to new detections × gallery size. Costs recall
  on anything that resurfaces after the window closes — a backpack set
  down, picked back up an hour later, and matched again would be missed.
- **Candidate pruning by camera topology.** Only compare across cameras
  that have a plausible handoff between them (adjacent, on a route),
  using a topology graph. Cuts the comparison count sharply. Costs
  maintenance: the graph has to be kept current as cameras are added,
  removed, or physically moved, and a wrong edge either misses real
  handoffs or wastes the pruning.
- **ANN index** (FAISS, HNSW, pgvector, Milvus). Replaces exhaustive
  comparison with an approximate nearest-neighbour lookup. Only pays off
  once `Matcher`'s similarity is a real CLIP embedding rather than today's
  placeholder (see the note on that in the matcher itself) — indexing a
  placeholder buys nothing. Costs infrastructure: an index to run,
  tune, and keep in sync with whatever retention policy applies to
  Tracked Objects.
- **LSH bucketing.** Similar shape to an ANN index — trades exhaustive
  recall for bounded cost — but cheaper to run and coarser. Reasonable
  when approximate-nearest-neighbour infrastructure isn't worth standing
  up yet.

None of these is free, and none of them is a correctness fix — they're all
the same trade: less exhaustive, more bounded, and quietly worse recall
unless that's measured on purpose.

**Measuring the recall that trade costs.** Run the same batch of footage
through two passes: whatever bounded method is live, and an offline,
unbounded `combinations(backpacks, 2)` pass with no window or pruning.
Diff the two Confirmed Match sets. Anything exhaustive found that the
bounded pass didn't is a missed match — a measured recall number for that
batch, not a guess, and something to tune the bounded parameters against
(widen the window, add a topology edge, loosen an ANN setting) until it
clears whatever bar the risk tolerance sets.

That ceiling is relative to this project's own similarity function, not
an independent ground truth: if CLIP similarity itself misses a true
match, exhaustive comparison misses it too, since it's running the same
check over every pair instead of a bounded subset. This technique checks
whether bounding the search space cost matches the system could already
find — not whether the system is right about what a match is, which
needs human-labeled ground truth instead. And exhaustive comparison is
still `O(n²)`: a batch job to run on a sample on a schedule, not
something to run at full scale, let alone over all history.

## Closed-loop deployment

Not every site this could watch can reach the internet — but it's worth
being precise about which ones. A typical enterprise SOC is connected,
not isolated: it needs continuous access to logs, cloud services, and
threat-intel feeds. Air-gapping isn't a SOC property; it's a property of
what's being monitored. OT/ICS, critical infrastructure, defense, and
classified facilities often run their operational networks isolated —
sometimes a true air gap, more often segmented and only loosely
internet-routable — and whatever monitors them has to be deployed inside
that enclave rather than assume it can phone out. Physical-security video
is exactly the kind of system that tends to end up inside one of those
enclaves. There's a more mundane reason too: plenty of camera and VMS
estates are just old. They were installed before cloud integration was
the default, never got upgraded, and stayed offline out of inertia and
budget rather than policy. A real version of this product would need to
sell on-prem as well as hosted — not every customer's network looks like
a typical cloud-connected SOC, and not every offline site is offline on
purpose.

This project already leans that way: narrative drafting runs on a local
Ollama model rather than a hosted API, specifically so the whole pipeline
can run offline (see
[ADR 0002](adr/0002-local-llm-for-report-drafting.md)). Separate work
comparing local models for agentic tool-calling tasks found they can hold
up reasonably well offline. That's not proof it holds up here — matching
and narrative drafting are a different workload — but it's the reason
going local for this project isn't a leap of faith.

Whichever option gets picked from the camera-count section above has to
run fully on-prem too. That rules out hosted vector-DB SaaS unless it has
a self-hosted option, and it rules out any "just call an API" shortcut for
the matching side the same way ADR 0002 already ruled it out for
narrative drafting.
