# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Flask REST API backed by Neo4j for drug prediction using Graph Neural Networks with attention mechanisms. Serves predictions and attention trees for disease-drug pairs via a graph database.

## Commands

### Development
```bash
# Install dependencies (uv preferred)
uv pip install -e .

# Run dev server
python application.py
python application.py --host 0.0.0.0 --port 5000 --debug

# Docker Compose (starts Neo4j + Flask app)
docker-compose up -d
docker-compose logs -f app
```

### Code Quality
```bash
black .                # Format (100 char line length, Python 3.14 target)
ruff check .           # Lint
ruff check --fix .     # Auto-fix lint issues
```

### Testing
```bash
pytest                 # Run tests
pytest -x              # Stop on first failure
pytest --cov           # With coverage
```

## Architecture

**Entry point:** `application.py` — Flask app factory (`create_app()`) with CLI arg parsing.

**Blueprints:**
- `api.py` — REST endpoints under `/api/` (diseases, attention, drug_predictions, link_pred)
- `vis.py` — Static frontend file serving (`/`, `/static/`, `/data/`)

**Core modules:**
- `database.py` — `Neo4jApp` class wrapping all Neo4j operations. Uses Flask's `g` object via `get_db()` for request-scoped sessions. Handles graph construction from CSV attention data and pickle prediction files.
- `config.py` — Environment-based config hierarchy: `Config` → `ProductionConfig` / `DevelopmentConfig` / `TestingConfig`
- `utils.py` — Custom JSON encoder for numpy.float32 serialization

**Data flow:** CSV/pickle files → Neo4j graph (batch inserts of 5000) → Cypher queries → tree structures → JSON API responses.

**Graph query pattern:** Root node → hop-1 neighbors (limited by `DB_ROOT_CHILDREN_LIMIT`, default 500) → hop-2 neighbors (limited by `DB_HOP1_CHILDREN_LIMIT`, default 50) → hierarchical tree via `get_tree()`.

## Configuration

All config via environment variables (`.env` file, see `.env.example`). Key variables:
- `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD`, `NEO4J_DATABASE` — database connection
- `DB_ROOT_CHILDREN_LIMIT`, `DB_HOP1_CHILDREN_LIMIT`, `DB_TOP_N_PREDICTIONS` — query limits
- `FLASK_ENV`, `FLASK_DEBUG`, `SERVER_HOST`, `SERVER_PORT` — server settings

## Node Types in Graph

anatomy, biological_process, cellular_component, disease, drug, effect/phenotype, exposure, gene/protein, molecular_function, pathway

## Key Data Files (in `data/`)

- `attention_all.csv` (~866 MB) — attention weights between node pairs across GNN layers
- `result.pkl` (~41 MB) — pickled prediction dictionary with disease-drug scores under `"prediction"` → `"rev_indication"`
