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

## Demo without Docker
Fills a throwaway SQLite database with sample people, posts, comments and a report.
Run from `backend/` in Git Bash, then start the website as in the root README. Log in as
`ayesha@kindcircle.test` or `moderator@kindcircle.test` with the password `demo1234`.
```bash
export DATABASE_URL=sqlite:///demo.db JWT_SECRET=local-demo-secret-that-is-long-enough-123 UPLOAD_DIR=demo-uploads
python demo_seed.py
python -m uvicorn app.main:app --port 8000
```
Delete `demo.db` to start again. This is for demos only: real data lives in MySQL.
