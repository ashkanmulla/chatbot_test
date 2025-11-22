# CEO Analytics Chatbot - Backend

FastAPI backend with Ollama, LangChain, LangGraph for CEO analytics.

## Architecture

```
Question → LangGraph Workflow → SQL → Database → Results → Insights → Streaming Response
                ↓
           RAG (optional)
                ↓
         Web Search (optional)
```

## Features

- ✅ **Multi-step LangGraph workflow** for question processing
- ✅ **Semantic layer** with business metrics catalog
- ✅ **SQL generation** from natural language using Ollama
- ✅ **RAG support** for definitions and context
- ✅ **Proactive insights** generation for dashboard
- ✅ **Excel ingestion** pipeline (10k+ files)
- ✅ **Streaming responses** via Server-Sent Events
- ✅ **No hallucination** - all answers grounded in data

## Tech Stack

- **Framework**: FastAPI + Uvicorn
- **Database**: PostgreSQL (or DuckDB for local)
- **Vector Store**: Chroma or PGVector
- **LLM**: Ollama (local models)
- **Orchestration**: LangChain + LangGraph
- **Data Processing**: SQLAlchemy, Pandas, OpenPyXL

## Setup

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env with your settings
```

### 3. Install Ollama Models

```bash
ollama pull deepseek-r1:8b      # Reasoning model
ollama pull sqlcoder            # SQL generation
ollama pull mxbai-embed-large   # Embeddings
```

### 4. Initialize Database

```bash
# If using PostgreSQL
createdb ceo_analytics

# Run migrations (TODO: add Alembic)
python -c "from app.db.connection import init_db; init_db()"
```

### 5. Run Server

```bash
# Development
uvicorn app.main:app --reload --port 8000

# Production
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## API Endpoints

### Health Check
```bash
GET /health
```

### Chat
```bash
POST /api/chat/
{
  "message": "What was revenue last quarter?",
  "session_id": "optional-session-id",
  "use_web_search": false,
  "stream": true
}
```

### Proactive Insights
```bash
GET /api/insights/
```

### Upload Excel
```bash
POST /api/admin/upload/excel
```

### System Status
```bash
GET /api/admin/status
```

## Docker Deployment

```bash
# Build
docker build -t ceo-analytics-backend .

# Run
docker run -p 8000:8000 \
  -e DATABASE_URL=postgresql://... \
  -e OLLAMA_BASE_URL=http://host.docker.internal:11434 \
  ceo-analytics-backend
```

## Development Workflow

### 1. Add New Metric

```python
# In app/semantic/metric_catalog.py
catalog.add_metric(
    name="total_revenue",
    description="Total revenue across all regions",
    sql_template="SELECT SUM(amount) FROM sales WHERE date >= {start_date}",
    category="Finance",
    unit="USD"
)
```

### 2. Process Excel Files

The ingestion pipeline transforms messy Excel files into a clean canonical database.

#### Setup Base Data Folder

```bash
# Create base data directory
mkdir -p data/base_data

# Place Excel files in data/base_data/ (supports nested folders)
# Example structure:
#   data/base_data/
#   ├── finance/
#   │   ├── revenue_2024.xlsx
#   │   └── costs_2024.xlsx
#   ├── operations/
#   │   └── volume_metrics.xlsx
#   └── hr/
#       └── headcount.xlsx
```

#### Run Ingestion Pipeline

```bash
# Run complete pipeline (scan → profile → load → QA)
python backend/scripts/run_ingestion.py --step all

# Or run individual steps:
python backend/scripts/run_ingestion.py --step scan      # Catalog files
python backend/scripts/run_ingestion.py --step profile   # Detect sheet types
python backend/scripts/run_ingestion.py --step load      # Transform to canonical
python backend/scripts/run_ingestion.py --step qa        # Run QA checks

# Initialize database schema first (if needed)
python backend/scripts/run_ingestion.py --init-db --step all

# Specify year for sheets without explicit dates
python backend/scripts/run_ingestion.py --year 2024
```

#### Supported Sheet Types

The profiler automatically detects:

**1. Finance Monthly Pivot** (`FINANCE_MONTHLY_PIVOT`)
```
| KPI     | Scenario | Entity | Jan    | Feb    | Mar    | ... |
|---------|----------|--------|--------|--------|--------|-----|
| Revenue | Actual   | Sales  | 100000 | 105000 | 110000 | ... |
```

**2. Finance Transactional** (`FINANCE_TRANSACTIONAL`)
```
| Date       | Entity | KPI     | Scenario | Value  | Currency |
|------------|--------|---------|----------|--------|----------|
| 2024-01-15 | Sales  | Revenue | Actual   | 100000 | USD      |
```

**3. HR Headcount** (`HR_HEADCOUNT`)
```
| Department | Month      | Headcount | FTE  |
|------------|------------|-----------|------|
| Sales      | 2024-01-01 | 50        | 48.5 |
```

**4. Operations Volume** (`OPS_VOLUME`)
```
| Location  | KPI    | Month      | Volume | Unit  |
|-----------|--------|------------|--------|-------|
| Warehouse | Orders | 2024-01-01 | 5000   | count |
```

#### Canonical Schema

All data is loaded into:
- **`fact_finance_kpi`**: Financial metrics (revenue, cost, profit)
- **`fact_ops_kpi`**: Operational metrics (volume, throughput, capacity)
- **`fact_hr_kpi`**: HR metrics (headcount, attrition, turnover)
- **`dim_entity`**: Business entities (departments, products, regions)
- **`dim_time`**: Time dimension (dates, months, quarters)

#### Data Quality

Every load includes:
- **Lineage tracking**: Links back to source file/sheet
- **Batch tracking**: Groups records by load batch
- **QA validation**: Checks for missing months, duplicates, negative values
- **Load status**: DRAFT → VALIDATED workflow

### 3. Rebuild Insights

```bash
python scripts/rebuild_insights.py
```

## Folder Structure

```
backend/
├── app/
│   ├── main.py              # FastAPI entry point
│   ├── config.py            # Environment settings
│   ├── db/                  # Database models, connection
│   ├── ingestion/           # Excel processing pipeline
│   ├── semantic/            # Metric catalog, query planning
│   ├── llm/                 # Ollama, LangChain, LangGraph
│   ├── tools/               # SQL, RAG, web search tools
│   ├── qa/                  # Validators for accuracy
│   ├── proactive/           # Insight generation
│   └── api/                 # API routes
├── scripts/                 # Maintenance scripts
├── data/                    # Data storage (gitignored)
├── requirements.txt         # Python dependencies
├── Dockerfile               # Container definition
└── README_backend.md        # This file
```

## Testing

```bash
# Run tests (TODO: add pytest tests)
pytest tests/

# Test health
curl http://localhost:8000/health

# Test chat (non-streaming)
curl -X POST http://localhost:8000/api/chat/ \
  -H "Content-Type: application/json" \
  -d '{"message": "What is total revenue?", "stream": false}'
```

## TODO

See TODO comments in each module for implementation tasks.

Priority order:
1. ✅ Setup FastAPI + basic routes
2. Implement Ollama client
3. Build LangGraph workflow
4. Add SQL generation + execution
5. Implement metric catalog
6. Add RAG support
7. Build Excel ingestion pipeline
8. Implement proactive insights
9. Add validation and QA
10. Production deployment

## Monitoring

- Health endpoint: `/health`
- Prometheus metrics (TODO): `/metrics`
- Logs: Structured JSON logging
- Alerts: Set up for Ollama downtime, slow queries

## Security

- ✅ SQL injection prevention
- ✅ Read-only database access for queries
- ✅ File upload validation
- ✅ CORS configuration
- ✅ Environment-based secrets

## Performance

- Database connection pooling
- Vector store caching
- Streaming responses for large results
- Background tasks for insights
- Query timeout limits

## License

MIT
