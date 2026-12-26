# Model footage ingestion as a seam, not a file read

The Pipeline needs camera footage, and for this PoC that's always two
recorded clips. We modeled the boundary as a **Footage Source** seam — "a
way to ingest footage" — rather than hardcoding file reads throughout the
Pipeline, and implemented only a Recorded Clip adapter behind it. The
alternative (just reading files directly wherever footage is needed) is
simpler today but bakes "static files" into the architecture itself: a
future reader would have to guess whether that was deliberate scope or an
oversight, and swapping to a live feed later would mean re-architecting
rather than adding an adapter. Given this project exists partly to
demonstrate architectural judgment, the seam is worth the small extra
effort now.
