# KindCircle: project status

This is the living summary, carried between Claude sessions. **Update it at the end of every session.** The newest entries go at the top of the log.

## Snapshot (as of 2026-12-01)

- **Current sprint:** Sprint 1 (Jira sprint id 2) is active and was extended to **Dec 3**. KC-11 is In Progress and KC-12…16 are To Do.
- **Next:** finish Sprint 1 by Dec 3, then close it in Jira, start Sprint 2 and generate `docs/sprints/sprint-02.md`.
- **Schedule:** on 2026-12-01 everything after Sprint 1 moved back 5 days. The final sprint now ends **Jan 17, 2027**. There's still no slack.
- **Drafts:** all Sprint 1 deliverables (SRS, tokens, 14 wireframes, API contract, ER diagram) are on the `sprint/01-handoff` branch. Each member copies their own files onto their feature branch and opens their PR (sprint-01.md, GIT-GUIDE section G).
- **Code:** none yet. The repo has the plan, the backlog, the guides and the PR template.

## Sprint calendar (5 days each, 09:00 +06)

| Sprint | Jira id | Epic | Stories | Dates | State | Sprint file |
|---|---|---|---|---|---|---|
| 1 Repo Audit & Requirements | 2 | KC-1 | KC-11…16 | Nov 23 → Dec 3 (extended) | active | [sprint-01.md](sprints/sprint-01.md) |
| 2 Foundation, API & DB | 3 | KC-2 | KC-17…21 | Dec 3 → Dec 8 | future | – |
| 3 Identity & Profiles | 4 | KC-3 | KC-22…26 | Dec 8 → Dec 13 | future | – |
| 4 Social Networking | 5 | KC-4 | KC-27…32 | Dec 13 → Dec 18 | future | – |
| 5 Messaging & Notifications | 6 | KC-5 | KC-33…35 | Dec 18 → Dec 23 | future | – |
| 6 Blood Coordination | 7 | KC-6 | KC-36…41 | Dec 23 → Dec 28 | future | – |
| 7 Verification & Impact Ledger | 8 | KC-7 | KC-42…45 | Dec 28 → Jan 2 | future | – |
| 8 Health Intelligence MVP | 9 | KC-8 | KC-46…49 | Jan 2 → Jan 7 | future | – |
| 9 Campaigns & Community Reports | 10 | KC-9 | KC-50…53 | Jan 7 → Jan 12 | future | – |
| 10 Testing, Security & Deployment | 11 | KC-10 | KC-54…61 | Jan 12 → Jan 17 | future | – |

Story owners per sprint are in `jira-backlog.csv` (Assignee column).

## Decisions made
- Stack: React 18 + Vite, FastAPI, MySQL 8, Leaflet, WebSocket. External APIs: Nominatim and Open-Meteo.
- Git: one branch per story, `feature/KC-<n>-<slug>`, PR to `main`, **merge commit** (no squash), Bahar reviews cross-layer PRs.
- Sprints: 5 days, back to back, starting 2026-11-23. Sprint 1 was extended to Dec 3 and the rest shifted 5 days (decided 2026-12-01).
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
- **2026-12-01**: Built Sprint 1 for everyone on `sprint/01-handoff`: SRS, design tokens, 7 social and 7 blood/map/dashboard wireframes (SVG), OpenAPI 3.1 contract (50 paths, validated) and ER diagram (27 tables, enums match the contract). Added the handoff flow to sprint-01.md, GIT-GUIDE section G and CLAUDE.md.
- **2026-12-01**: Extended Sprint 1 to Dec 3 and shifted Sprints 2–10 by 5 days in Jira, so the project now ends Jan 17.
- **2026-12-01**: Added `CLAUDE.md`, `docs/STATUS.md`, `docs/GIT-GUIDE.md` and `docs/sprints/sprint-01.md` (the sprint-file system).
- **2026-11-23**: Wrote plan.md and the backlog CSV, created Jira project KC (10 epics, 51 stories), assigned everyone, dated the 10 sprints and started Sprint 1.
