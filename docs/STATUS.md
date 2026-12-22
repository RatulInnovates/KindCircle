# KindCircle: project status

This is the living summary, carried between Claude sessions. **Update it at the end of every session.** The newest entries go at the top of the log.

## Snapshot (as of 2026-12-22)

- **Sprint 1** (Jira id 2): all files are merged into `main` (KC-11 to KC-21). Jira still shows KC-13, 14 and 17 to 21 as To Do, so it needs updating.
- **Sprint 2** (Jira id 4): all 11 stories (KC-22 to KC-32) are merged. The media file route is added to the API contract (PR #29). Not started or closed in Jira yet.
- **Tested:** the main flow in a real browser on SQLite, 11 API tests, and the Postman collection. CI runs the API tests on MySQL and Postman on every pull request. Not yet run on Docker and MySQL in a browser.
- **Handoff branches:** `sprint/01-handoff` (PR #2) and `sprint/02-handoff` (PR #8) are never merged.
- **Summary for the team:** [progress-summary.md](progress-summary.md)
- **Next:** update Jira (Done, close Sprint 1, start Sprint 2), then plan Sprint 3.

## Sprint calendar (6 sprints, 09:00 +06)

| Sprint | Jira id | Epics | Stories | Dates | State | Sprint file |
|---|---|---|---|---|---|---|
| 1 Requirements, Foundation, API & Database | 2 | KC-1, KC-2 | KC-11…21 | Dec 15 → Dec 20 | active | [sprint-01.md](sprints/sprint-01.md) |
| 2 Identity, Profiles & Social Networking | 4 | KC-3, KC-4 | KC-22…32 | Dec 20 → Dec 26 | built, merged | [sprint-02.md](sprints/sprint-02.md) |
| 3 Messaging, Notifications & Blood Coordination | 6 | KC-5, KC-6 | KC-33…41 | Dec 26 → Jan 1 | future | – |
| 4 Verification, Impact Ledger & Health Intelligence | 8 | KC-7, KC-8 | KC-42…49 | Jan 1 → Jan 7 | future | – |
| 5 Campaigns & Community Reports | 10 | KC-9 | KC-50…53 | Jan 7 → Jan 12 | future | – |
| 6 Testing, Security & Deployment | 11 | KC-10 | KC-54…61 | Jan 12 → Jan 17 | future | – |

Sprint 2 is heavy (11 stories, including the whole social module), so plan it carefully. Story owners are in `jira-backlog.csv` (Assignee column).

## Decisions made
- Stack: React 18 + Vite, FastAPI, MySQL 8, Leaflet, WebSocket. External APIs: Nominatim and Open-Meteo.
- Git: one branch per story, `feature/KC-<n>-<slug>`, PR to `main`, **merge commit** (no squash), Bahar reviews cross-layer PRs.
- Sprints: 6 sprints of about 6 days, back to back, Dec 15 → Jan 17 (re-planned 2026-12-18, replacing the 10-sprint plan from 2026-11-23). Phases and epics are unchanged; each sprint covers one or two.
- Repo is public. Protect `main` with a GitHub ruleset (Ratul clicks it, as KC-11).
- "Build sprint N" means Claude drafts everyone's part on `sprint/NN-handoff`, and each member commits their own files from their own account (decided 2026-12-01).
- Moderators also act as verifiers (no separate verifier role). Points: blood donation 50, volunteering 20, campaign 10, community report 5 (SRS draft, 2026-12-01).

## Open decisions
- Free MySQL host (TiDB Cloud Serverless or Aiven)
- Email/push notifications: keep or defer

## Reference
- Jira site `bscse-team-gevtns82.atlassian.net`, cloudId `7fcfd4a1-e940-42b3-b8d6-1bba9c5d5bc4`, project `KC`, board id `1`
- Jira accountIds:
  - Bahar `712020:f43725f4-4cb5-4b07-91f6-1e6785496d04`
  - Sumaiya `712020:3a382de3-ba65-48a5-9762-8a5b42377afd`
  - Urbashi `712020:81209724-3a8d-4124-8dad-051ea209f956`
  - Ratul `712020:22ca2c9f-874e-460d-91d9-f081c464d277`
  - Sadek `712020:92c5cf6d-bf3a-4148-9989-295e73c93221`
- Atlassian MCP notes:
  - Assignee format is `{"assignee": {"accountId": "..."}}`.
  - Sprint `update` clears any field you omit, so resend name and goal every time.
  - Sprint start/close is `manageJiraSprint` via executeDestructive.
- GitHub: https://github.com/RatulInnovates/KindCircle (public, owner: Ratul)

## Session log
- **2026-12-22**: Sprint 2 stories were pushed by their owners and merged one by one (PRs #18 to #28). Sadek's KC-22 had a conflict in `db/seeds/seed.py`; Ratul resolved it with a merge commit that kept Sadek's commit. Added the media file route to the API contract (PR #29) and wrote `docs/progress-summary.md`.
- **2026-12-20**: Built Sprint 2 (KC-22…32) for everyone on `sprint/02-handoff`: auth and roles, profiles, social API, uploads, React screens, Postman and CI steps. Checked: 11 API tests (SQLite and MySQL), a browser run of the main flow on SQLite, Postman, and each merge step. Jira not changed.
- **2026-12-20**: Claude drafted KC-17 to KC-21 (React and FastAPI scaffolds, first Alembic migration and seeds, Docker Compose, CI) on `sprint/01-handoff`; CI is green there. KC-13 and KC-14 drafts were already there. Nothing of these is on `main` yet: each owner copies and commits their own files (sprint-01.md).
- **2026-12-18**: Checked the repo and Jira. Found the sprint re-plan (10 → 6 sprints) and updated STATUS.md, sprint-01.md (new scope KC-17…21, current state, definition of done), plan.md and GIT-GUIDE. Nothing built yet for KC-12 to KC-14 and KC-17 to KC-21.
- **2026-12-01**: Built Sprint 1 for everyone on `sprint/01-handoff`: SRS, design tokens, 7 social and 7 blood/map/dashboard wireframes (SVG), OpenAPI 3.1 contract (50 paths, validated) and ER diagram (27 tables, enums match the contract). Added the handoff flow to sprint-01.md, GIT-GUIDE section G and CLAUDE.md.
- **2026-12-01**: Extended Sprint 1 to Dec 3 and shifted Sprints 2–10 by 5 days in Jira, so the project now ends Jan 17.
- **2026-12-01**: Added `CLAUDE.md`, `docs/STATUS.md`, `docs/GIT-GUIDE.md` and `docs/sprints/sprint-01.md` (the sprint-file system).
- **2026-11-23**: Wrote plan.md and the backlog CSV, created Jira project KC (10 epics, 51 stories), assigned everyone, dated the 10 sprints and started Sprint 1.
