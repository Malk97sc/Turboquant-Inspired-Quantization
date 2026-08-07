# Getting Started

## Prerequisites

- Python 3.13+
- [uv](https://docs.astral.sh/uv/) package manager
- Git

## Installation

```bash
git clone https://github.com/Malk97sc/turboquant
cd turboquant
uv sync --frozen --group dev
```

For retrieval benchmarks requiring FAISS:

```bash
uv sync --frozen --group dev --group benchmarks
```

## Verify Installation

```bash
uv run pytest
```

All 99 tests should pass.

## Quick Start

```python
import torch
from turboquant_minimal import MinTurboQuant, MinTurboQuantIndex

codec = MinTurboQuant(dim=128, n_bits=4, seed=42)
index = MinTurboQuantIndex(codec)
index.add(torch.randn(1_000, 128))
scores, labels = index.search(torch.randn(10, 128), k=10)
```

## Documentation Build

```bash
uv sync --frozen --group dev --group docs
uv run mkdocs serve
```

Opens the documentation site at `http://localhost:8000`.
