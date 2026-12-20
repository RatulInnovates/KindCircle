# KindCircle API (FastAPI)

```bash
cd backend
python -m venv .venv && source .venv/Scripts/activate   # macOS/Linux: .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # then edit it
uvicorn app.main:app --reload
```

`http://localhost:8000/health` shows the API and database state, and `/docs` shows the endpoints.
Check your changes with `ruff check .` and `pytest`.
