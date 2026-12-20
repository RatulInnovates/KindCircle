# Sprint 2: Identity, Profiles & Social Networking

**Jira sprint id:** 4 · **Epics:** KC-3 and KC-4 · **Dates:** 2026-12-20 → 2026-12-26
**Sprint goal:** a person can register, set up a profile, post, comment, vote and report, and a moderator can act on reports.
**Model:** Opus for auth and permissions (KC-23, KC-29), Sonnet for the rest.
**How to push:** [docs/GIT-GUIDE.md](../GIT-GUIDE.md), sections B and G.

## Before anyone starts

**Sprint 1 code must be on `main` first** (KC-17 to KC-21, and the KC-19 files in particular). These files build on it. Check that `backend/`, `frontend/` and `db/` exist on `main`.

The commands below **replace whole files**. If someone changed one of your files on `main` since Sprint 1, run `git diff origin/sprint/02-handoff -- <file>` before committing and keep their change.

## Who does what

| Member | Story | Branch | Deliverable |
|---|---|---|---|
| Sadek | KC-22 | `feature/KC-22-identity-tables` | `db/migrations/versions/0002_identity.py`, `db/seeds/seed.py` |
| Ratul | KC-23 | `feature/KC-23-auth-api` | `backend/requirements.txt`, `backend/pyproject.toml`, `backend/app/db.py` and 7 more |
| Ratul | KC-24 | `feature/KC-24-profiles-api` | `backend/app/modules/users`, `backend/tests/test_auth.py` |
| Sumaiya | KC-25 | `feature/KC-25-auth-ui` | `frontend/src/App.jsx`, `frontend/src/main.jsx`, `frontend/src/api/client.js` and 2 more |
| Bahar | KC-26 | `feature/KC-26-auth-tests` | `postman`, `.github/workflows/ci.yml` |
| Sadek | KC-27 | `feature/KC-27-social-tables` | `db/migrations/versions/0003_social.py` |
| Ratul | KC-28 | `feature/KC-28-social-api` | `backend/app/modules/social/models.py`, `backend/app/modules/social/router.py` |
| Ratul | KC-29 | `feature/KC-29-media-uploads` | `backend/app/storage.py`, `backend/app/modules/social/media.py`, `backend/tests/test_social.py` and 2 more |
| Sumaiya | KC-30 | `feature/KC-30-feed-ui` | `frontend/src/features/feed` |
| Sumaiya | KC-31 | `feature/KC-31-report-ui` | `frontend/src/features/report` |
| Urbashi | KC-32 | `feature/KC-32-report-queue` | `frontend/src/features/moderation` |

## Dependencies and merge order

1. KC-22 → KC-23 → KC-24, then KC-26
2. KC-27 → KC-28 → KC-29
3. KC-25 → KC-31 → KC-30, and KC-32 after KC-25

Each PR passes CI only if the ones it depends on are already merged. This order was checked step by step: lint, tests and build pass after every merge. Ratul and Sadek go first, since everyone else waits on them.

The load is uneven (Ratul 4 stories, Urbashi 1), so **Urbashi reviews the frontend PRs** and tries KC-24 and KC-29 by hand.

The code was drafted by Claude as one set. Each owner runs it, reads it, changes what they disagree with, and should be able to explain it at the demo.

---

## Sadek

### KC-22

Migration `0002` and the seed script, which now gives sample users roles and empty profiles.

**Done when:** `alembic upgrade head`, then the seed, works on an empty database; `alembic downgrade base` cleans it. Know why refresh tokens are stored as hashes.
**Reviewers:** Ratul, Bahar.
```bash
git checkout main && git pull origin main
git checkout -b feature/KC-22-identity-tables
git fetch origin sprint/02-handoff
git checkout origin/sprint/02-handoff -- db/migrations/versions/0002_identity.py db/seeds/seed.py
# run it, read it, change what you want, then:
git add db/migrations/versions/0002_identity.py db/seeds/seed.py
git commit -m "KC-22: add user_roles, profiles and refresh_tokens"
git push -u origin feature/KC-22-identity-tables
```

### KC-27

Migration `0003`. One vote per user per post and one report per user per target are enforced by the database.

**Done when:** Upgrade and downgrade both work on MySQL.
**Reviewers:** Ratul, Bahar.

**Start after KC-22 is merged.**
```bash
git checkout main && git pull origin main
git checkout -b feature/KC-27-social-tables
git fetch origin sprint/02-handoff
git checkout origin/sprint/02-handoff -- db/migrations/versions/0003_social.py
# run it, read it, change what you want, then:
git add db/migrations/versions/0003_social.py
git commit -m "KC-27: add media, post, comment, vote and report tables"
git push -u origin feature/KC-27-social-tables
```

---

## Ratul

### KC-23

JWT login (15 minutes) with single-use refresh tokens, login rate limit, and server-side role checks. `main.py` now picks up any new router by itself.

**Done when:** Register, log in and `GET /api/v1/auth/me` work in `/docs`. `JWT_SECRET` needs at least 32 characters, or register and login fail.
**Reviewers:** Bahar, Sadek.

**Start after KC-22 is merged.**
```bash
git checkout main && git pull origin main
git checkout -b feature/KC-23-auth-api
git fetch origin sprint/02-handoff
git checkout origin/sprint/02-handoff -- backend/requirements.txt backend/pyproject.toml backend/app/db.py backend/app/models.py backend/app/security.py backend/app/deps.py backend/app/schemas.py backend/app/main.py backend/app/modules/auth/router.py backend/tests/conftest.py
# run it, read it, change what you want, then:
git add backend/requirements.txt backend/pyproject.toml backend/app/db.py backend/app/models.py backend/app/security.py backend/app/deps.py backend/app/schemas.py backend/app/main.py backend/app/modules/auth/router.py backend/tests/conftest.py
git commit -m "KC-23: add register, login, refresh and role checks"
git push -u origin feature/KC-23-auth-api
```

### KC-24

Profile update, donor and requester roles, public profile. Location is rounded to about 1 km and expires after 48 hours.

**Done when:** `pytest` passes; a user can't become a donor without a blood group, or give themselves admin.
**Reviewers:** Bahar, Sumaiya.

**Start after KC-23 is merged.**
```bash
git checkout main && git pull origin main
git checkout -b feature/KC-24-profiles-api
git fetch origin sprint/02-handoff
git checkout origin/sprint/02-handoff -- backend/app/modules/users backend/tests/test_auth.py
# run it, read it, change what you want, then:
git add backend/app/modules/users backend/tests/test_auth.py
git commit -m "KC-24: add profile and self-service role endpoints"
git push -u origin feature/KC-24-profiles-api
```

### KC-28

The social API and the moderator queue.

**Done when:** Endpoints match `docs/api-contract.yaml` and appear in `/docs`.
**Reviewers:** Sadek, Sumaiya.

**Start after KC-27 is merged.**
```bash
git checkout main && git pull origin main
git checkout -b feature/KC-28-social-api
git fetch origin sprint/02-handoff
git checkout origin/sprint/02-handoff -- backend/app/modules/social/models.py backend/app/modules/social/router.py
# run it, read it, change what you want, then:
git add backend/app/modules/social/models.py backend/app/modules/social/router.py
git commit -m "KC-28: add posts, comments, votes, reports and moderation"
git push -u origin feature/KC-28-social-api
```

### KC-29

Uploads checked by file content, not name (images 5 MB, video 25 MB). Files are kept in a Docker volume. This also adds `GET /api/v1/media/files/{key}`, which is **not in the API contract yet**: add it in a small contract PR.

**Done when:** `pytest` passes; a renamed `.exe` is rejected.
**Reviewers:** Bahar, Urbashi.

**Start after KC-28 is merged.**
```bash
git checkout main && git pull origin main
git checkout -b feature/KC-29-media-uploads
git fetch origin sprint/02-handoff
git checkout origin/sprint/02-handoff -- backend/app/storage.py backend/app/modules/social/media.py backend/tests/test_social.py backend/Dockerfile docker-compose.yml
# run it, read it, change what you want, then:
git add backend/app/storage.py backend/app/modules/social/media.py backend/tests/test_social.py backend/Dockerfile docker-compose.yml
git commit -m "KC-29: add file upload with type and size checks"
git push -u origin feature/KC-29-media-uploads
```

---

## Bahar

### KC-26

Postman collection for auth, and two new CI steps: the API tests again on real MySQL, and the collection against `docker compose`.

**Done when:** Import both files into Postman and run the collection with the API up; CI is green on your PR.
**Reviewers:** Ratul, Sadek.

**Start after KC-23 is merged.**
```bash
git checkout main && git pull origin main
git checkout -b feature/KC-26-auth-tests
git fetch origin sprint/02-handoff
git checkout origin/sprint/02-handoff -- postman .github/workflows/ci.yml
# run it, read it, change what you want, then:
git add postman .github/workflows/ci.yml
git commit -m "KC-26: add Postman auth collection and run it in CI"
git push -u origin feature/KC-26-auth-tests
```

---

## Sumaiya

### KC-25

Login, register, profile, automatic token refresh, and form styles. Each feature now lists its pages in `features/<name>/routes.jsx`.

**Done when:** `npm run lint && npm run build` pass; you can register, edit your profile and log out in the browser, on a phone width too.
**Reviewers:** Urbashi, Ratul.

**Start after KC-24 is merged.**
```bash
git checkout main && git pull origin main
git checkout -b feature/KC-25-auth-ui
git fetch origin sprint/02-handoff
git checkout origin/sprint/02-handoff -- frontend/src/App.jsx frontend/src/main.jsx frontend/src/api/client.js frontend/src/styles/app.css frontend/src/features/auth
# run it, read it, change what you want, then:
git add frontend/src/App.jsx frontend/src/main.jsx frontend/src/api/client.js frontend/src/styles/app.css frontend/src/features/auth
git commit -m "KC-25: add login, register and profile screens"
git push -u origin feature/KC-25-auth-ui
```

### KC-31

The report button and dialog. The feed uses it, so it merges before KC-30.

**Done when:** `npm run lint && npm run build` pass. You can only try it on screen after KC-30.
**Reviewers:** Urbashi.

**Start after KC-25 is merged.**
```bash
git checkout main && git pull origin main
git checkout -b feature/KC-31-report-ui
git fetch origin sprint/02-handoff
git checkout origin/sprint/02-handoff -- frontend/src/features/report
# run it, read it, change what you want, then:
git add frontend/src/features/report
git commit -m "KC-31: add report dialog"
git push -u origin feature/KC-31-report-ui
```

### KC-30

Feed, post composer with photos or video, votes, post page with comments and replies.

**Done when:** In the browser: post with a photo, vote, comment, reply, report.
**Reviewers:** Urbashi, Ratul.

**Start after KC-29 and KC-31 is merged.**
```bash
git checkout main && git pull origin main
git checkout -b feature/KC-30-feed-ui
git fetch origin sprint/02-handoff
git checkout origin/sprint/02-handoff -- frontend/src/features/feed
# run it, read it, change what you want, then:
git add frontend/src/features/feed
git commit -m "KC-30: add feed, composer and comments"
git push -u origin feature/KC-30-feed-ui
```

---

## Urbashi

### KC-32

The moderator page at `/admin/reports`.

**Done when:** Log in as `moderator@kindcircle.test` (seeded), report something from another account, then remove it and dismiss another.
**Reviewers:** Sumaiya, Ratul.

**Start after KC-25 is merged.**
```bash
git checkout main && git pull origin main
git checkout -b feature/KC-32-report-queue
git fetch origin sprint/02-handoff
git checkout origin/sprint/02-handoff -- frontend/src/features/moderation
# run it, read it, change what you want, then:
git add frontend/src/features/moderation
git commit -m "KC-32: add moderator report queue"
git push -u origin feature/KC-32-report-queue
```

---

## Definition of done (Sprint 2)
- [ ] KC-22 … KC-32 each have a PR merged into `main`, approved by someone else
- [ ] Jira KC-22 … KC-32 are in Done
- [ ] CI is green on `main`
- [ ] With `docker compose up` and `npm run dev`: register, post, comment, vote, report and moderate all work
- [ ] The media file route is added to `docs/api-contract.yaml`
- [ ] `docs/STATUS.md` updated with the sprint outcome

## Known limits (fine for now, fix before real users)
- Tokens are kept in `localStorage`.
- Login rate limits live in the server's memory.
- A post page shows the first 50 comments.
- Avatar upload and admin account management aren't built.
