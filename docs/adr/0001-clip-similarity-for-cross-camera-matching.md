# Use generic CLIP similarity for cross-camera matching, not a trained re-identification model

Confirmed Match (linking a Tracked Object across cameras) needs some way to judge
"is this the same object." We considered training or fine-tuning a dedicated
re-identification embedding model, which is what a production system would
use, but chose CLIP image embeddings compared by cosine similarity instead:
no training data exists for this project, CLIP is pretrained and free to run
locally, and at this scale (one object class, two cameras, a short demo clip)
it's accurate enough to demonstrate the real mechanism. The trade-off is
accepted and documented as a known limitation: CLIP is a generalist model
doing a job it wasn't trained for, so it would produce more false matches at
real-world scale with many similar-looking objects and no camera-topology
constraints. See `docs/architecture.md`.
