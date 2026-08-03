# ADR 0002: Rate-matched retrieval comparisons

Status: accepted

Retrieval comparisons must use equal nominal code bits per vector. The benchmark derives the PQ
subquantizer count from dimension, TurboQuant bits per coordinate, and PQ bits per subcode, then
rejects any non-integral or dimension-incompatible configuration.

Historical non-rate-matched artifacts remain immutable for provenance, but public documentation
labels them exploratory. Corrected runs use a different output directory and report uncertainty
across seeds.
