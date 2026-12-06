# TravelIntel AI

**Fault-Tolerant Data Engineering & eSIM Recommendation Platform**

An end-to-end ETL platform that automates the ingestion, transformation, validation, and recommendation of travel eSIM offers from heterogeneous supplier sources.

**Python · FastAPI · PostgreSQL · SQLAlchemy · n8n · Docker · Pytest**

## Architecture Blueprint

```mermaid
flowchart TD
    A["n8n — Workflow Orchestration"] --> B["FastAPI — Secured REST API"]
    B --> C["Supplier Manager"]

    C --> D["Supplier A — CSV"]
    C --> E["Supplier B — JSON"]

    D --> F["Bronze — Raw Storage"]
    E --> F

    F --> G["Schema Drift Detection"]
    G --> H["Automatic Schema Evolution"]
    H --> I["Data Normalization"]
    I --> J["Validation & Deduplication"]

    J -->|Valid| K["PostgreSQL — UPSERT"]
    J -->|Invalid| L["Quarantine Storage"]

    K --> M["Recommendation Engine"]
    M --> N["REST API — Personalized Offers"]

    C -.->|Supplier failure| O["Failure Reporting"]

    classDef orchestration fill:#4338ca,color:#fff,stroke:#6366f1
    classDef processing fill:#0369a1,color:#fff,stroke:#38bdf8
    classDef storage fill:#047857,color:#fff,stroke:#34d399
    classDef failure fill:#991b1b,color:#fff,stroke:#f87171

    class A,B,C orchestration
    class G,H,I,J,M processing
    class F,K,N storage
    class L,O failure
```

## Engineering Highlights

| Feature | Implementation |
|---|---|
| Multi-source ingestion | Extensible CSV and JSON adapters |
| Bronze storage | Timestamped raw data snapshots |
| Schema drift | Automatic detection of missing and unexpected fields |
| Schema evolution | Configuration-driven field mapping |
| Data quality | Validation, normalization and deduplication |
| Fault tolerance | Supplier failure isolation and partial recovery |
| Quarantine | Rejected records stored with detailed error reasons |
| Idempotency | Composite primary keys and PostgreSQL upserts |
| Orchestration | Scheduled ETL execution with n8n |
| API security | API key authentication |
| Recommendations | Rule-based matching of traveler requirements |

## Verified Results

| Metric | Normal execution | Supplier failure |
|---|---:|---:|
| Available suppliers | 2 | 1 |
| Collected offers | 12 | 9 |
| Valid offers | 7 | 4 |
| Quarantined offers | 5 | 5 |
| Pipeline status | Success | Partial success |

- **67 automated tests passing**
- Zero failed tests
- Database idempotency verified through repeated ingestion
- Supplier failure and recovery tested through n8n

## Technology Stack

| Layer | Technologies |
|---|---|
| Programming | Python 3.13 |
| Backend | FastAPI, Pydantic |
| Database | PostgreSQL, SQLAlchemy |
| Orchestration | n8n |
| Containerization | Docker, Docker Compose |
| Testing | Pytest |
| Version control | Git, GitHub |

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/offers` | Retrieve and filter offers |
| GET | `/offers/{offer_id}` | Retrieve a specific offer |
| GET | `/offers/recommend` | Personalized recommendations |
| POST | `/offers/import` | Import JSON offers |
| POST | `/imports/multi-supplier` | Trigger the V2 ETL pipeline |

**Recommendation example:**

```http
GET /offers/recommend?country=France&min_data_gb=10&trip_days=15&max_budget=20
```

## Getting Started

```bash
git clone https://github.com/FirasAbidhiaf/TravelIntel-AI.git
cd TravelIntel-AI
python -m pip install -r requirements.txt
```

Create a `.env` file:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=travelintel
DB_USER=your_username
DB_PASSWORD=your_password
IMPORT_API_KEY=your_private_api_key
```

Initialize an empty PostgreSQL database using `sql/init.sql`.

```bash
# Execute the ETL pipeline
python -m src.collect_suppliers

# Start FastAPI
python -m uvicorn src.api:app --host 0.0.0.0 --port 8000

# Run automated tests
python -m pytest -q
```

Swagger documentation: http://localhost:8000/docs

For workflow automation, import the V2 workflow from `workflows/`, configure Header Auth credentials and set the timezone to `Europe/Paris`.

## Roadmap

- [x] Core ETL pipeline and REST API
- [x] Multi-supplier architecture
- [x] Schema drift and evolution
- [x] Fault tolerance and data quarantine
- [x] PostgreSQL integration and idempotency
- [x] n8n workflow orchestration
- [ ] Historical offer and price tracking
- [ ] Machine learning anomaly detection
- [ ] AI-powered recommendations
- [ ] CI/CD and cloud deployment
- [ ] Frontend dashboard

## Author

**Firas Abidhiaf**

Software Engineer | MSc Data Engineering for AI

[GitHub](https://github.com/FirasAbidhiaf)

---

*Portfolio project using fictional supplier datasets. Recommendations are currently rule-based. Fresh database initialization, unattended scheduling and external alert delivery remain to be verified or completed.*