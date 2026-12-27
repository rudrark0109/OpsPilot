# OpsPilot

**An incremental data pipeline, analytics API, and delay-prediction service for NYC 311 service requests.**

OpsPilot ingests public NYC 311 data on a schedule, validates and stores it in PostgreSQL, serves it through a fast query API, and predicts which requests are likely to take unusually long to resolve. It is built the way a small production data team would build it: idempotent ingestion, quarantined bad data, measured performance, leakage-safe ML, containers, CI, and monitoring.

<!-- Uncomment after T7 (CI) is merged:
![CI](https://github.com/rudrark0109/OpsPilot/actions/workflows/ci.yml/badge.svg)
-->

> **Status: planning complete, implementation starting.**
> This README only describes what is built when a checkbox below is ticked. Results are filled in from real, measured runs and never estimated. See [Status](#status).

---

## Why this project

City operations teams work with millions of service requests (noise complaints, heating failures, potholes) but face three recurring problems:

1. **Stale data.** Analysts re-download files by hand.
2. **Slow, unreliable access.** Raw exports are hard to query and easy to misread.
3. **No early warning.** Nobody can tell which requests are likely to drag on for weeks.

OpsPilot addresses all three with a reproducible pipeline and a model that is evaluated honestly against a simple baseline.

## What it does

| Capability | Description |
|---|---|
| **Incremental ingestion** | Pulls NYC 311 data from the Socrata SODA2.1 API using paging, retries with backoff, and a watermark. Re-running never creates duplicates. |
| **Data quality gate** | Every record is validated. Bad records are quarantined with a reason instead of being silently dropped. Every run logs fetched, inserted, updated and rejected counts. |
| **Query API** | FastAPI service with filtered, keyset-paginated record queries and aggregate statistics. |
| **Delay prediction** | A gradient-boosted model predicts resolution time from information known when a request is created. It is compared against a per-agency, per-complaint baseline on a time-based test split. |
| **Operations** | Docker Compose setup, CI, scheduled ingestion, Prometheus metrics, structured logs, drift checks and a runbook. |

## Architecture

```mermaid
flowchart LR
    S[NYC Open Data<br/>Socrata SODA2.1] --> C[Socrata client<br/>paging, retries, backoff]
    C --> V[Validation]
    V -->|valid| U[(service_requests)]
    V -->|invalid| R[(rejected_records)]
    C --> RAW[(raw_requests)]
    U --> API[FastAPI]
    U --> ML[Feature building<br/>and training]
    ML --> M[Model artifact<br/>+ MLflow]
    M --> API
    SCH[Scheduler] --> C
    API --> MET[Prometheus metrics]
```

Full design, data model and decisions: [docs/PROJECT_DESCRIPTION.md](docs/PROJECT_DESCRIPTION.md).

## Tech stack

Python 3.12 · PostgreSQL 16 · SQLAlchemy 2 · Alembic · FastAPI · Pydantic v2 · httpx · tenacity · scikit-learn · LightGBM · MLflow · Docker · GitHub Actions · pytest · ruff · Prometheus client · Airflow (scheduling)

## Quickstart

> These commands become valid as the corresponding tasks are completed (scaffolding in T1, containers in T11). Until then they describe the intended interface.

```bash
git clone https://github.com/rudrark0109/OpsPilot.git
cd OpsPilot
cp .env.example .env        # add your Socrata app token and database URL

docker compose up -d db
alembic upgrade head
python -m opspilot.ingestion.run --since 2025-01-01 --until 2025-02-01   # backfill one month
uvicorn opspilot.api.main:app --reload                                   # http://localhost:8000/docs
```

Or run everything in containers:

```bash
docker compose up                         # db + migrations + API
docker compose run --rm ingest            # one-off ingestion job
```

### Configuration

| Variable | Purpose |
|---|---|
| `SOCRATA_APP_TOKEN` | Free app token from NYC Open Data (sent as `X-App-Token`). |
| `DATABASE_URL` | PostgreSQL connection string for the app. |
| `TEST_DATABASE_URL` | Separate database used by the test suite. |
| `MODEL_PATH` | Path to the trained model artifact (optional; `/predict` returns 503 without it). |

## API overview

| Endpoint | Purpose |
|---|---|
| `GET /health` | Liveness and database connectivity. |
| `GET /requests` | Filtered, keyset-paginated list (agency, complaint type, borough, status, date range). |
| `GET /requests/{unique_key}` | A single request. |
| `GET /stats/by-agency` | Counts and resolution-time statistics per agency. |
| `GET /stats/by-complaint` | Same, per complaint type. |
| `GET /runs` | Recent ingestion runs with row counts and status. |
| `POST /predict` | Predicted resolution time for a new request, plus the baseline's prediction. |
| `GET /model/info` | Model version, training range, metrics, features. |
| `GET /metrics` | Prometheus metrics. |

Interactive docs are served at `/docs` when the API is running.

## Machine learning approach

- **Target:** resolution time (closed date minus created date) for closed requests. The exact definition and its limits are documented before training.
- **No leakage:** features come only from information available at the moment a request is created. A forbidden-columns list and automated tests enforce this.
- **Time-based split:** train on older periods, validate and test on newer ones. No random splits for headline numbers.
- **Baseline first:** the model must beat the median resolution time per agency and complaint type.
- **Known limitation:** requests that are still open have no resolution time, so training on closed requests biases toward faster cases. This is handled and discussed explicitly in the design docs.

## Repository layout

```
opspilot/
  clients/      Socrata API client (the only module that talks to Socrata)
  ingestion/    validation, upsert, watermark, runner CLI
  db/           SQLAlchemy models and sessions
  api/          FastAPI app, routers, schemas, services
  ml/           target, features, split, baseline, training, evaluation
migrations/     Alembic migrations
tests/          mirrors opspilot/
scripts/        exploration, EXPLAIN, drift and load-test scripts
docs/           design docs, decisions, performance notes, runbook
```

## Status

Each box is ticked only when the work is merged and tested.

**Phase A: Data and backend**
- [ ] T1 Scaffold and data exploration
- [ ] T2 Database schema and migrations
- [ ] T3 Hardened Socrata client
- [ ] T4 Validation and quarantine
- [ ] T5 Incremental ingestion runner
- [ ] T6 Analytics API, T6b indexes and performance pass
- [ ] T7 Continuous integration

**Phase B: Machine learning**
- [ ] T8 Target, features, time split, baseline
- [ ] T9 Training, evaluation, MLflow
- [ ] T10 Prediction endpoint

**Phase C: Production**
- [ ] T11 Containerization
- [ ] T12 Scheduled ingestion
- [ ] T13 Monitoring and benchmarks
- [ ] T14 Deployment and runbook

**Later (not started):** LLM-based trend explanations over verified query results, and an investigation agent that selects tools and produces evidence-backed reports.

## Results

*Filled in from measured runs after the relevant tasks are complete. Nothing below is estimated.*

| Area | Result |
|---|---|
| Rows ingested in backfill | _TBD (T5)_ |
| Re-run duplicates | _TBD (T5)_ |
| Rejected record rate | _TBD (T5)_ |
| Index speedup on key queries | _TBD (T6b)_ |
| API p95 latency under load | _TBD (T13)_ |
| Model vs. baseline on the test split | _TBD (T9)_ |

## Documentation

- [Project description](docs/PROJECT_DESCRIPTION.md): problem, requirements, architecture, data model, design decisions
- [Roadmap and working agreements](docs/ROADMAP.md)
- [Task prompts](docs/PROMPTS.md)
- [Agent instructions](AGENTS.md)
- Design docs, data notes, decisions log, performance notes: [docs/](docs/)

## Data source and attribution

Data comes from [NYC Open Data](https://opendata.cityofnewyork.us/), dataset *311 Service Requests from 2010 to Present* (`erm2-nwe9`), accessed through the Socrata Open Data API. The dataset is not redistributed in this repository. Please review NYC Open Data's terms of use before reusing it.

## Development

Work is organized as small, reviewed pull requests, one task each, with tests required for every change. See [docs/ROADMAP.md](docs/ROADMAP.md) for the workflow and [AGENTS.md](AGENTS.md) for the rules AI coding agents follow in this repo.

```bash
pip install -e ".[dev]"
pytest
ruff check . && ruff format --check .
```

## License

_To be chosen by the repository owner (for example MIT) and added as `LICENSE`._

## Author

Rudraksh Kokane · [GitHub](https://github.com/rudrark0109) · [LinkedIn](https://linkedin.com/in/rudrark0109)
