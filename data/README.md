# Local datasets

Datasets are intentionally not committed. The Phase 8 real-data benchmark uses
the canonical SIFT1M layout:

```text
data/
└── sift/
    ├── sift_base.fvecs   # 1,000,000 x 128 float32 vectors
    └── sift_query.fvecs  # 10,000 x 128 float32 vectors
```

Acquire and validate those files with:

```bash
uv run scripts/fetch_sift1m.py
uv run scripts/fetch_sift1m.py --verify-only
```

The script downloads the public ANN SIFT1M archive from the TexMex/IRISA FTP
source, extracts only the required files, validates their record layouts and
dimensions, and prints SHA-256 checksums. Keep the printed checksums with a
published run. The original archive may have separate usage terms; it is not
redistributed by this repository.

Phase 8 normalizes vectors and uses cosine/inner-product search, not the
canonical SIFT1M L2 protocol. A real run fails explicitly if either required
file is absent. Use `--dataset synthetic` only for an intentional synthetic
workload.
