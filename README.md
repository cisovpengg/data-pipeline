# Data Pipeline

ETL data pipeline demonstrating blast radius analysis with Avarion AI governance.

## Blast Radius Demo

This repository showcases how changes to shared dependencies affect multiple modules:

```
src/core/config.py (RESTRICTED)
    │
    ├──► src/extractors/api_extractor.py
    ├──► src/transformers/normalize.py
    └──► src/loaders/warehouse.py
```

**Blast Radius:** Modifying `config.py` affects 3 modules.

## AI Governance

| Path | AI Agent | Status |
|------|----------|--------|
| `src/extractors/` | GitHub Copilot | Allowed |
| `src/transformers/` | Claude Code | Allowed |
| `src/core/` | None | Restricted |
| `src/loaders/` | None | Restricted |

## Quick Start

```bash
pip install -r requirements.txt
python -m src.run_pipeline
```
