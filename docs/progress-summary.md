# KindCircle: what we have done so far

*Written 2026-12-22, in simple words. For the exact current state, see [STATUS.md](STATUS.md).*

KindCircle is a social network and public-health platform for our CSE 3422 project. We build it in 6 sprints of about 6 days, from Dec 15 to Jan 17.

## How we work
- Every story has its own branch (`feature/KC-<number>-<name>`), then a pull request, one approval from someone else, and a merge into `main`.
- A robot check (CI) runs on every pull request: lint, tests, build, and a real MySQL database.
- For each sprint, Claude drafted the files for everyone on a "handoff" branch that is never merged. Each member then copied **their own files** onto their own branch, read them, and pushed them from their own GitHub account. The draft branches are `sprint/01-handoff` and `sprint/02-handoff`.

## Sprint 1: foundation (done, except Jira)
Goal: a project skeleton that runs from the web page to the API to the database.

| Member | What they did |
|---|---|
| **Bahar** | KC-11: set up the repo, the `protect-main` rule and the PR template. KC-12: wrote the SRS (requirements document). KC-20: Docker Compose for MySQL and the API. KC-21: the CI checks. |
| **Sumaiya** | KC-13: colours and fonts (design tokens) and the social screen wireframes. KC-17: the React + Vite web app skeleton with routing, layout and API client. |
| **Urbashi** | KC-14: wireframes for the blood request, donor list, map, health and admin screens. |
| **Ratul** | KC-15: the API contract (every endpoint, 50 paths). KC-18: the FastAPI backend skeleton with the error format and `/health`. Also the sprint plans, `STATUS.md`, the git guide, Jira setup and moving the SRS to `docs/srs.md`. |
| **Sadek** | KC-16: the database diagram (27 tables). KC-19: Alembic, the first migration (roles and users) and the seed script with the 64 districts. |

Result: all of this is merged into `main` and CI is green.

## Sprint 2: accounts, profiles and social (all 11 stories merged)
Goal: people can register, set up a profile, post, comment, vote and report, and moderators can act on reports.

| Member | Story | State |
|---|---|---|
| **Sadek** | KC-22: user_roles, profiles and refresh_tokens tables | **merged** |
| **Sadek** | KC-27: posts, comments, votes, reports and media tables | **merged** |
| **Ratul** | KC-23: register, login, refresh tokens and role checks | **merged** |
| **Ratul** | KC-24: profile and role endpoints | **merged** |
| **Ratul** | KC-28: posts, comments, votes, reports and moderation API | **merged** |
| **Ratul** | KC-29: file uploads with type and size checks | **merged** |
| **Bahar** | KC-26: Postman collection for auth, and running it in CI | **merged** |
| **Sumaiya** | KC-25: login, register and profile screens | **merged** |
| **Sumaiya** | KC-31: report button and dialog | **merged** |
| **Sumaiya** | KC-30: feed, post composer, votes and comments | **merged** |
| **Urbashi** | KC-32: moderator report queue | **merged** |

Each story went in as its own pull request, in the order given in [sprints/sprint-02.md](sprints/sprint-02.md). Sadek also had to fix a conflict on KC-22, which Ratul resolved without touching Sadek's commit.

## What was tested
- The whole Sprint 2 set was run together in a real browser (on SQLite): register, edit profile, post with a photo, vote, comment, reply, report, token refresh and moderate. It worked.
- The API tests (11) pass, and the same tests pass on a real MySQL database in CI.
- The Postman collection passes against the app running in Docker.
- CI now runs the API tests on MySQL and the Postman collection on every pull request.
- Not yet tested: the whole thing together on Docker and MySQL with a browser.

## Still to do
- In Jira, mark the finished stories Done, close Sprint 1 and start Sprint 2.
- Run the finished app once on Docker and MySQL with a browser.
- Sprints 3 to 6: messaging, blood requests and the map, verification and points, health data, campaigns, final testing and deployment.

## Known shortcuts (fine for now)
- Login tokens are kept in the browser's `localStorage`.
- Login rate limits are kept in the server's memory.
- A post page shows only the first 50 comments.
- Avatar upload is not built.
