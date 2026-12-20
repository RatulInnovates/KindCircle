# Sprint 1: Requirements, Foundation, API & Database

**Jira sprint id:** 2 · **Epics:** KC-1 and KC-2 · **Dates:** 2026-12-15 → **2026-12-20** (re-planned on 2026-12-18; the sprint plan went from 10 sprints to 6)
**Sprint goal:** repo ready, SRS, wireframes, API contract and ER diagram merged to `main`, plus a skeleton that runs end to end with CI: `/health` works from UI → API → DB locally.
**Model:** Opus for the design stories (KC-12 to KC-16), Sonnet for the scaffolding stories (KC-17 to KC-21).
**How to push:** [docs/GIT-GUIDE.md](../GIT-GUIDE.md), section B.

## Where things stand (2026-12-18)

| Story | Owner | Jira | Repo |
|---|---|---|---|
| KC-11 repo rules | Bahar | Done | `protect-main` ruleset is active. Collaborators incomplete: only Bahar has access, Sumaiya's invite is still pending, Urbashi and Sadek aren't invited. |
| KC-12 SRS | Bahar | To Do | Merged (PR #4), but as `srs.md` in the repo root. **Move it to `docs/srs.md`** (`git mv srs.md docs/srs.md`) so its relative links work, then mark KC-12 Done. |
| KC-13 tokens and social wireframes | Sumaiya | To Do | Not started on `main` |
| KC-14 blood, map and dashboard wireframes | Urbashi | To Do | Not started on `main` |
| KC-15 API contract | Ratul | Done | Merged (PR #3) |
| KC-16 ER diagram | Sadek | Done | **Not on `main`.** `db/er-diagram.md` doesn't exist yet. Open the PR (steps below), or move the card back to In Review. |
| KC-17 to KC-21 | see below | To Do | Not started |

**Only 2 days are left in this sprint,** so push the design files first (KC-12 to KC-16) and start KC-18, KC-17 and KC-19 in parallel.

## Who does what

| Member | Story | Branch | Deliverable |
|---|---|---|---|
| Bahar | KC-11 | `feature/KC-11-repo-rules` | Collaborators, labels, PR rules |
| Bahar | KC-12 | `feature/KC-12-srs` | `docs/srs.md` |
| Sumaiya | KC-13 | `feature/KC-13-social-wireframes` | `docs/design/tokens.md`, `docs/design/social-wireframes.md` + `docs/design/img/` |
| Urbashi | KC-14 | `feature/KC-14-blood-map-wireframes` | `docs/design/blood-map-dashboard-wireframes.md` + `docs/design/img/` |
| Ratul | KC-15 | `feature/KC-15-api-contract` | `docs/api-contract.yaml` |
| Sadek | KC-16 | `feature/KC-16-er-diagram` | `db/er-diagram.md` |
| Sumaiya | KC-17 | `feature/KC-17-react-scaffold` | `frontend/` (Vite + React 18 app) |
| Ratul | KC-18 | `feature/KC-18-fastapi-scaffold` | `backend/` (FastAPI app) |
| Sadek | KC-19 | `feature/KC-19-mysql-schema-v1` | `db/` (Alembic and the first migration) |
| Bahar | KC-20 | `feature/KC-20-docker-compose` | `docker-compose.yml`, `backend/Dockerfile` |
| Bahar | KC-21 | `feature/KC-21-ci-actions` | `.github/workflows/ci.yml` |

**Dependencies:**
- Bahar's SRS role list (Guest, User, Requester, Donor, Moderator, Admin) feeds everyone. Push a first draft early so the others can follow it.
- Ratul and Sadek must use the same entity and field names: API schemas must match the ER tables. Agree on them on day 1.
- Sumaiya pushes `tokens.md` first. Urbashi uses the same colours and type, and KC-17 turns them into CSS variables.
- KC-17, KC-18 and KC-19 can start at the same time. KC-18 follows `docs/api-contract.yaml`, and KC-19 follows `db/er-diagram.md`.
- KC-20 (Docker) needs KC-18 and KC-19 merged. KC-21 (CI) needs KC-17 and KC-18 merged.
- Urbashi has only KC-14 this sprint, so Urbashi also reviews the KC-17 and KC-20 PRs.

## Your draft is ready (added 2026-12-01)

Claude drafted every deliverable together, so the names already match across the SRS, the API contract and the ER diagram. The drafts are on the branch **`sprint/01-handoff`**. That branch is never merged. Each of you copies **only your own files** onto your own feature branch and commits them from your own account, so the work counts as yours. The steps are in [GIT-GUIDE.md section G](../GIT-GUIDE.md#g-taking-your-files-from-a-handoff-branch).

Before you commit, **read your files and change anything you disagree with.** You present this at the demo. The commands in each section below already include the copy step.

| Member | Files to copy from `sprint/01-handoff` |
|---|---|
| Bahar | `docs/srs.md` (already merged, see "Where things stand") |
| Sumaiya | `docs/design/tokens.md`, `docs/design/social-wireframes.md`, `docs/design/img/social-*.svg` |
| Urbashi | `docs/design/blood-map-dashboard-wireframes.md`, `docs/design/img/blood-*.svg` |
| Ratul | `docs/api-contract.yaml` (already merged) |
| Sadek | `db/er-diagram.md` |

The wireframes are low-fidelity SVGs that GitHub renders. You can replace them with Figma exports later under the same file names.

---

## Bahar: KC-11, KC-12

**KC-11 Repo rules.** The repo belongs to Ratul's personal account, so Ratul has to click the settings while Bahar decides what they are.
1. Ratul: *Settings → Collaborators → Add people*. Add all four teammates with Write access.
2. *Settings → General → Pull Requests*. Allow **merge commits** only and tick "Automatically delete head branches".
3. Protect `main`. Go to *Settings → Rules → Rulesets → New branch ruleset*, target `main`, and turn on:
   - Require a pull request before merging, with 1 approval
   - Block force pushes
   - Restrict deletions
4. Optional: install the **GitHub for Jira** app so branches and PRs show up on the KC cards. Our naming already includes the keys.

There's no code for KC-11. Close it in Jira once the steps are done.

**KC-12 SRS.** Create `docs/srs.md` with:
- Purpose and scope
- The six roles and their permissions
- Functional requirements per module: auth, social, messaging, blood, impact, health, campaigns, admin
- User stories in the form "As a … I want … so that …", each with acceptance criteria
- Non-functional requirements: privacy, consent-based location, performance, security
- External APIs (Nominatim, Open-Meteo)
- Out of scope

Source: the slides and `plan.md`.
```bash
git checkout main && git pull origin main
git checkout -b feature/KC-12-srs
git fetch origin sprint/01-handoff
git checkout origin/sprint/01-handoff -- docs/srs.md
# read it, edit what you want, then:
git add docs/srs.md
git commit -m "KC-12: add SRS draft with roles and user stories"
git push -u origin feature/KC-12-srs
```
Open the PR and ask **all four** to review it, since everyone builds on it.

## Sumaiya: KC-13

1. `docs/design/tokens.md`: colours (primary, danger for urgent blood, success, neutrals, plus dark mode), type scale, spacing and radius. Push this **first**.
2. `docs/design/social-wireframes.md`: one section per screen (login, register, feed, post composer, post with comments, profile, report dialog). Embed images from `docs/design/img/` (export them from Figma, Excalidraw or photographed sketches), or add Figma links.
3. For each screen: purpose, main components, empty, loading and error states, and the mobile layout.
```bash
git checkout main && git pull origin main
git checkout -b feature/KC-13-social-wireframes
git fetch origin sprint/01-handoff
# 1) tokens first, so Urbashi can use them
git checkout origin/sprint/01-handoff -- docs/design/tokens.md
git add docs/design/tokens.md
git commit -m "KC-13: add design tokens"
git push -u origin feature/KC-13-social-wireframes
# 2) the screens and their images
git checkout origin/sprint/01-handoff -- docs/design/social-wireframes.md docs/design/img/social-login.svg docs/design/img/social-register.svg docs/design/img/social-feed.svg docs/design/img/social-composer.svg docs/design/img/social-post-detail.svg docs/design/img/social-profile.svg docs/design/img/social-report-dialog.svg
git add docs/design/social-wireframes.md docs/design/img/
git commit -m "KC-13: add social screen wireframes"
git push
```
Reviewers: Bahar and Urbashi.

## Urbashi: KC-14

`docs/design/blood-map-dashboard-wireframes.md` covers: blood request form, request detail with status timeline, donor list with filters, response review, the map with approximate locations, health dashboard (heatmap and trend chart with disclaimer), and admin dashboard. Use Sumaiya's tokens and the same section format.
```bash
git checkout main && git pull origin main
git checkout -b feature/KC-14-blood-map-wireframes
git fetch origin sprint/01-handoff
git checkout origin/sprint/01-handoff -- docs/design/blood-map-dashboard-wireframes.md docs/design/img/blood-request-form.svg docs/design/img/blood-request-detail.svg docs/design/img/blood-donor-list.svg docs/design/img/blood-responses.svg docs/design/img/blood-map.svg docs/design/img/blood-health-dashboard.svg docs/design/img/blood-admin-dashboard.svg
git add docs/design/blood-map-dashboard-wireframes.md docs/design/img/
git commit -m "KC-14: add blood request and donor screens"
git push -u origin feature/KC-14-blood-map-wireframes
```
If both of you add images to `docs/design/img/`, give them a prefix (`social-…` or `blood-…`) so the names never collide. Reviewers: Bahar and Sumaiya.

## Ratul: KC-15

`docs/api-contract.yaml` (OpenAPI 3.1):
- Endpoints for each module, under `/api/v1/...`, matching the module list in the SRS
- Request and response schemas, plus JWT bearer auth
- Role required per endpoint
- Error format and pagination format
- WebSocket events described in a `x-websocket` section or in `description`

Check it in https://editor.swagger.io before pushing.
```bash
git checkout main && git pull origin main
git checkout -b feature/KC-15-api-contract
git fetch origin sprint/01-handoff
git checkout origin/sprint/01-handoff -- docs/api-contract.yaml
git add docs/api-contract.yaml
git commit -m "KC-15: draft auth and social endpoints"
git push -u origin feature/KC-15-api-contract
```
Reviewers: Bahar and Sadek (names must match the ER), plus one frontend person.

## Sadek: KC-16

`db/er-diagram.md` contains a Mermaid `erDiagram` block, which GitHub renders, plus a table list with primary keys, foreign keys, unique constraints and the important indexes. Cover:
- users and roles, profiles
- posts, comments, votes, reports, media
- conversations, messages, notifications
- blood_requests, blood_responses, request_status_history
- activities, evidence, impact_ledger (unique award per activity)
- disease_observations, geocode_cache, campaigns, community_reports
```bash
git checkout main && git pull origin main
git checkout -b feature/KC-16-er-diagram
git fetch origin sprint/01-handoff
git checkout origin/sprint/01-handoff -- db/er-diagram.md
git add db/er-diagram.md
git commit -m "KC-16: add ER diagram for core and social tables"
git push -u origin feature/KC-16-er-diagram
```
Reviewers: Bahar and Ratul.

---

## Sumaiya: also KC-17

**KC-17 React + Vite scaffold** in `frontend/`:
- `package.json` with React 18, Vite, `react-router-dom`, `axios`; `index.html`, `vite.config.js`
- `src/main.jsx`, `src/App.jsx` with routes `/`, `/login`, `/register` as placeholders, and a layout with the `TabBar` (mobile) and sidebar (desktop)
- `src/styles/tokens.css`: the variables from `docs/design/tokens.md`, with light and dark values
- `src/api/client.js`: an axios instance with `baseURL` from `VITE_API_URL` and an error handler for the `{ error: { code, message } }` format
- `.env.example` with `VITE_API_URL=http://localhost:8000`, and `frontend/README.md` with the run steps

**Done when:** `npm install && npm run dev` shows the layout, and the home page shows "API: ok / DB: ok" from `GET /health`. Reviewers: Urbashi and Bahar.
```bash
git checkout main && git pull origin main
git checkout -b feature/KC-17-react-scaffold
git fetch origin sprint/01-handoff
git checkout origin/sprint/01-handoff -- frontend
# run it, read it, change what you want, then:
git add frontend/
git commit -m "KC-17: scaffold React + Vite app with routing, layout and API client"
git push -u origin feature/KC-17-react-scaffold
```

## Ratul: also KC-18

**KC-18 FastAPI scaffold** in `backend/`:
- `app/main.py` creating the app, CORS (only `FRONTEND_ORIGIN`), and the routers
- `app/config.py` with `pydantic-settings` (`DATABASE_URL`, `JWT_SECRET`, `FRONTEND_ORIGIN`), `.env.example`
- `app/errors.py`: exception handlers that return the `Error` schema from the contract (401, 403, 404, 409, 422)
- `app/modules/{auth,social,messaging,blood,impact,health,campaigns,admin}/` with an empty `router.py` each
- `GET /health` returning `{ status, db, version }`, which runs `SELECT 1` against the database
- `requirements.txt` (fastapi, uvicorn, sqlalchemy, pymysql, pydantic-settings, pytest, httpx, ruff) and `tests/test_health.py`

**Done when:** `uvicorn app.main:app --reload` serves `/health` and `/docs`, and `pytest` passes. Reviewers: Bahar and Sadek.
```bash
git checkout main && git pull origin main
git checkout -b feature/KC-18-fastapi-scaffold
git fetch origin sprint/01-handoff
git checkout origin/sprint/01-handoff -- backend ':!backend/Dockerfile'
# run it, read it, change what you want, then:
git add backend/
git commit -m "KC-18: scaffold FastAPI app with config and error handling"
git push -u origin feature/KC-18-fastapi-scaffold
```

## Sadek: also KC-19

**KC-19 MySQL schema v1** in `db/`:
- `alembic.ini` and `db/migrations/env.py` reading `DATABASE_URL`
- Migration `0001_initial`: creates `roles` and `users` exactly as in `db/er-diagram.md`. KC-22 (next sprint) adds `user_roles`, `profiles` and `refresh_tokens`.
- `db/seeds/seed.py`: the 5 role rows, 1 admin, 1 moderator and 10 sample users, plus `db/seeds/districts.json` with the 64 districts
- `db/README.md`: how to run `alembic upgrade head` and the seed script

**Done when:** `alembic upgrade head` followed by the seed script works on an empty MySQL 8 database, and `alembic downgrade base` cleans it. Reviewers: Ratul and Bahar.
```bash
git checkout main && git pull origin main
git checkout -b feature/KC-19-mysql-schema-v1
git fetch origin sprint/01-handoff
git checkout origin/sprint/01-handoff -- db/alembic.ini db/migrations db/seeds db/README.md
# run it, read it, change what you want, then:
git add db/
git commit -m "KC-19: add Alembic setup, first migration and seeds"
git push -u origin feature/KC-19-mysql-schema-v1
```

## Bahar: also KC-20 and KC-21

**KC-20 Docker Compose:**
- `docker-compose.yml` with a `mysql:8` service (volume, healthcheck) and the `api` service built from `backend/Dockerfile`, with `.env` values passed in
- `backend/Dockerfile` (python slim, installs `requirements.txt`, runs uvicorn)
- A "Run it locally" section in `README.md`

**Done when:** `docker compose up` starts MySQL and the API, and `http://localhost:8000/health` returns `db: ok`. Reviewers: Ratul and Urbashi.

**KC-21 GitHub Actions CI** in `.github/workflows/ci.yml`, run on every PR:
- `backend` job: install, `ruff check`, `pytest`
- `frontend` job: `npm ci`, `npm run lint`, `npm run build`

**Done when:** a PR runs both jobs and they pass. After the first green run, add the check names to the `protect-main` ruleset under "Require status checks to pass". Reviewers: Ratul and Sumaiya.
```bash
git checkout main && git pull origin main
git checkout -b feature/KC-20-docker-compose
git fetch origin sprint/01-handoff
git checkout origin/sprint/01-handoff -- docker-compose.yml .dockerignore .env.example backend/Dockerfile README.md
git add docker-compose.yml .dockerignore .env.example backend/Dockerfile README.md
git commit -m "KC-20: add Docker Compose for local MySQL and API"
git push -u origin feature/KC-20-docker-compose
# then, from main again:
git checkout main && git pull origin main && git checkout -b feature/KC-21-ci-actions
git checkout origin/sprint/01-handoff -- .github/workflows/ci.yml
git add .github/workflows/ci.yml
git commit -m "KC-21: add CI for lint, tests and build"
git push -u origin feature/KC-21-ci-actions
```

**Code drafts (added 2026-12-20).** Claude wrote the KC-17 to KC-21 code too, and it's on `sprint/01-handoff`. CI passed there with all five together (lint, tests, build, migrations on MySQL 8, `docker compose up`). Run your part, read it and be ready to explain it.

**Merge in this order:** KC-18, then KC-19 and KC-17, then KC-20, and KC-21 last (its jobs need all the others).

---

## Definition of done (Sprint 1)
- [ ] Every story KC-11 … KC-21 has a PR merged into `main`, with one approval from someone else
- [ ] Jira KC-11 … KC-21 are in Done
- [ ] `docs/srs.md` is in `docs/` (not the repo root)
- [ ] `docker compose up` works and `/health` shows the UI, API and DB connected
- [ ] CI is green on a PR
- [ ] Entity names agree between `api-contract.yaml` and `er-diagram.md`
- [ ] `docs/STATUS.md` updated with the sprint outcome
