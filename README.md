# Healthcare API

A FastAPI application for managing patient medical records with AI-powered summary generation.

## Features

- Patient management (CRUD operations via MRN)
- Patient notes upload with automatic date extraction
- AI-powered patient summaries (supports Google Gemini, OpenAI, Anthropic)
- Pagination for patient listings
- PostgreSQL database with Alembic migrations
- Docker deployment

## Quick Start

### Using Docker (Recommended)

1. Clone the repository and navigate to the project directory

2. Copy the environment file and configure your LLM API key:
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and set one of: `GEMINI_API_KEY`, `OPENAI_API_KEY`, or `ANTHROPIC_API_KEY`

3. Start the services:
   ```bash
   docker-compose up --build
   ```

4. The API will be available at `http://localhost:8000`

### Local Development

1. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt
   ```

3. Set up PostgreSQL and update `DATABASE_URL` in `.env`

4. Run migrations:
   ```bash
   alembic upgrade head
   ```

5. Seed the database (optional):
   ```bash
   python scripts/seed_data.py
   ```

6. Start the server:
   ```bash
   uvicorn app.main:app --reload
   ```

## API Documentation

Interactive API documentation is available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## API Examples

### Create a Patient

```bash
curl -X POST http://localhost:8000/patients/ \
  -H "Content-Type: application/json" \
  -d '{
    "mrn": "patient--001",
    "first_name": "John",
    "last_name": "Doe",
    "date_of_birth": "1990-01-15"
  }'
```

### Get a Patient by MRN

```bash
curl http://localhost:8000/patients/patient--001
```

### List All Patients (with pagination)

```bash
curl "http://localhost:8000/patients/?page=1&limit=10"
```

### Upload a Patient Note

```bash
curl -X POST http://localhost:8000/notes/upload/patient--001 \
  -F "content=SOAP Note - Encounter Date: 2024-01-15
Patient presents with headache and fatigue.
Assessment: Tension headache.
Plan: Rest and OTC pain relief." \
  -F "note_type=encounter"
```

### Get Patient Summary (requires LLM API key)

```bash
curl http://localhost:8000/patients/patient--001/summary
```

### List Notes for a Patient

```bash
curl "http://localhost:8000/notes/?patient_mrn=patient--001"
```

## Linting and Formatting

This project uses `black` for code formatting and `ruff` for linting.

### Install dev dependencies

```bash
pip install -r requirements-dev.txt
```

### Run formatters and linters

```bash
# Format code with black
black .

# Check formatting without making changes
black --check .

# Run ruff linter
ruff check .

# Fix auto-fixable issues
ruff check --fix .
```

## Testing

Run tests with pytest:

```bash
pytest
```

Run with coverage:

```bash
pytest --cov=app --cov-report=term-missing
```

## Project Structure

```
healthcare-api/
├── app/
│   ├── main.py              # FastAPI application
│   ├── config.py            # Settings and configuration
│   ├── database.py          # Database connection
│   ├── models/              # SQLAlchemy models
│   ├── schemas/             # Pydantic schemas
│   ├── routers/             # API route handlers
│   └── services/            # Business logic
├── alembic/                 # Database migrations
├── scripts/                 # Utility scripts
├── tests/                   # Test suite
├── .github/workflows/       # CI/CD configuration
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `DATABASE_URL` | PostgreSQL connection string | Yes |
| `SECRET_KEY` | Application secret key | Yes |
| `DEBUG` | Enable debug mode | No |
| `GEMINI_API_KEY` | Google Gemini API key | One of these |
| `OPENAI_API_KEY` | OpenAI API key | for AI |
| `ANTHROPIC_API_KEY` | Anthropic API key | summaries |

## License

MIT
