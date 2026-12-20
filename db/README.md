# Database

```bash
pip install -r backend/requirements.txt
export DATABASE_URL="mysql+pymysql://kindcircle:change-me@localhost:3306/kindcircle"
export SEED_PASSWORD="pick-a-local-password"

alembic -c db/alembic.ini upgrade head     # create the tables
python db/seeds/seed.py                    # roles and sample users
alembic -c db/alembic.ini downgrade base   # remove the tables
```

- `er-diagram.md` is the design. Every schema change is a new migration in `migrations/versions/`.
- `seeds/districts.json` lists the 64 districts the API validates against.
