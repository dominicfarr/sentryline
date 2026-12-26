# Use a local LLM (Ollama, qwen3:8b) for incident report drafting, not a hosted API

The Automated Event Report needs an LLM to turn structured event-log facts
into readable prose — this is the one piece of the pipeline we deliberately
kept real rather than templated, since demonstrating LLM integration is the
point of the project. We chose a local model served by Ollama over a
hosted API (e.g. Claude) so the whole pipeline runs offline, with no API
key or per-call cost, consistent with this being a local-only PoC. The
trade-off: a locally-run 8B model will likely produce less polished prose
than a larger hosted model, and swapping providers later means redoing
prompt formatting, not just changing a config value. Accepted for this
project's scale; worth re-evaluating if report quality doesn't hold up in
practice.
