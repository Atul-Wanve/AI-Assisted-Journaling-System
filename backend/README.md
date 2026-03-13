# Backend (FastAPI)

## Setup

1. Create a virtual environment:
   ```bash
   python -m venv .venv
   .\.venv\Scripts\activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Run

```bash
uvicorn app.main:app --reload --port 8000
```

## API Endpoints

- `POST /entries` - Create a new journal entry
- `GET /entries` - List entries
- `GET /entries/{id}` - Get a single entry
- `GET /insights` - Get simple mood insights
