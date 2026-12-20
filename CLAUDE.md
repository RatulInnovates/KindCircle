# KindCircle: instructions for Claude

A humanitarian social network and public-health platform, built as a 5-person university project (CSE 3422, UIU).

**At the start of every session, read these first:**
1. `docs/STATUS.md`: current sprint, decisions, Jira IDs and the session log
2. `plan.md`: roles, requirement coverage, architecture, phases
3. The latest `docs/sprints/sprint-NN.md`

Stack: React 18 + Vite (`frontend/`), FastAPI (`backend/`), MySQL 8 with Alembic (`db/`), Leaflet, WebSocket.
Team: Bahar (lead/DevOps), Sumaiya (frontend A), Urbashi (frontend B), Ratul (backend), Sadek (database).

## When the user asks to "build / plan / start sprint N"

1. Read the sprint's stories from Jira:
   ```
   project = KC AND sprint = "<name>"
   ```
   Fall back to `jira-backlog.csv` (the Parent column is the phase/epic number) and the sprint calendar in `docs/STATUS.md`, which says which epics each sprint covers.
2. Create `docs/sprints/sprint-NN.md` with the same structure as `docs/sprints/sprint-01.md`:
   - Header: Jira sprint id, epic, dates, goal, model
   - "Who does what" table: member, story, branch `feature/KC-<n>-<slug>`, deliverable files
   - Dependencies between members
   - One section per member: exact files and paths, what "done" means, and the copy-paste git commands (checkout main, pull, branch, add, commit `KC-<n>: …`, push), plus reviewers
   - A definition-of-done checklist

   Every member gets work. If the backlog leaves someone idle, give them review, tests or docs for that sprint and say so.
3. With the user's OK, in Jira: close the previous sprint (move unfinished stories forward), start this one, and adjust dates if it is running late.
4. Update `docs/STATUS.md`: snapshot, calendar row (state and sprint file), and a session-log line.
5. **Build everyone's part.** "Build sprint N" means Claude writes every member's deliverables, not just one person's. Put them all on a branch `sprint/NN-handoff` with each file at its real path, then commit and push it. That branch is never merged. In each member's section of the sprint file, the git commands copy only that member's files with `git checkout origin/sprint/NN-handoff -- <files>` and commit them from the member's own account (`docs/GIT-GUIDE.md` section G). Keep names consistent across layers (API contract ↔ migrations ↔ UI).
6. Commit on a branch `sprint/NN-plan` with the message `KC-<epic>: sprint NN plan`, push it and open a PR. Don't push to `main` directly.

## When a member asks Claude to do their part

- Work only on their stories, on their `feature/KC-<n>-<slug>` branch, in their folders (see `docs/GIT-GUIDE.md` section D).
- Follow `docs/api-contract.yaml` and the `db/` migrations. If either needs to change, that change goes in its own PR first.
- Model split: Opus for planning, design and risky logic. Sonnet for implementation and tests.

## At the end of every session

Append to the `docs/STATUS.md` session log, and update the snapshot and decisions if anything changed.
