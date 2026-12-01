# Sprint 1: Repo Audit & Requirements

**Jira sprint id:** 2 · **Epic:** KC-1 · **Dates:** 2026-11-23 → 2026-11-28 (overran, still active on 2026-12-01)
**Sprint goal:** repo ready, plus the SRS, wireframes, API contract and ER diagram, all reviewed and merged to `main`.
**Model:** Opus for everything this sprint (it's design and planning work).
**How to push:** [docs/GIT-GUIDE.md](../GIT-GUIDE.md), section B.

## Who does what

| Member | Story | Branch | Deliverable |
|---|---|---|---|
| Bahar | KC-11 | `feature/KC-11-repo-rules` | Collaborators, labels, PR rules |
| Bahar | KC-12 | `feature/KC-12-srs` | `docs/srs.md` |
| Sumaiya | KC-13 | `feature/KC-13-social-wireframes` | `docs/design/tokens.md`, `docs/design/social-wireframes.md` + `docs/design/img/` |
| Urbashi | KC-14 | `feature/KC-14-blood-map-wireframes` | `docs/design/blood-map-dashboard-wireframes.md` + `docs/design/img/` |
| Ratul | KC-15 | `feature/KC-15-api-contract` | `docs/api-contract.yaml` |
| Sadek | KC-16 | `feature/KC-16-er-diagram` | `db/er-diagram.md` |

**Dependencies:**
- Bahar's SRS role list (Guest, User, Requester, Donor, Moderator, Admin) feeds everyone. Push a first draft early so the others can follow it.
- Ratul and Sadek must use the same entity and field names: API schemas must match the ER tables. Agree on them on day 1.
- Sumaiya pushes `tokens.md` first. Urbashi uses the same colours and type.

---

## Bahar: KC-11, KC-12

**KC-11 Repo rules.** The repo belongs to Ratul's personal account, so Ratul has to click the settings while Bahar decides what they are.
1. Ratul: *Settings → Collaborators → Add people*. Add all four teammates with Write access.
2. *Settings → General → Pull Requests*. Allow **merge commits** only and tick "Automatically delete head branches".
3. Branch protection on `main` isn't available for **private** repos on a free personal account. Either make the repo public or follow the "no direct push to main" rule by convention. Record the choice in `docs/STATUS.md`.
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
# write docs/srs.md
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
git add docs/design/tokens.md
git commit -m "KC-13: add design tokens"
git push -u origin feature/KC-13-social-wireframes
# ...continue screens, commit per screen
git add docs/design/social-wireframes.md docs/design/img/
git commit -m "KC-13: add feed and profile wireframes"
git push
```
Reviewers: Bahar and Urbashi.

## Urbashi: KC-14

`docs/design/blood-map-dashboard-wireframes.md` covers: blood request form, request detail with status timeline, donor list with filters, response review, the map with approximate locations, health dashboard (heatmap and trend chart with disclaimer), and admin dashboard. Use Sumaiya's tokens and the same section format.
```bash
git checkout main && git pull origin main
git checkout -b feature/KC-14-blood-map-wireframes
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
git add db/er-diagram.md
git commit -m "KC-16: add ER diagram for core and social tables"
git push -u origin feature/KC-16-er-diagram
```
Reviewers: Bahar and Ratul.

---

## Definition of done (Sprint 1)
- [ ] All 5 PRs merged into `main` with at least one approval each
- [ ] Jira KC-11 … KC-16 are in Done
- [ ] Entity names agree between `api-contract.yaml` and `er-diagram.md`
- [ ] `docs/STATUS.md` updated with the sprint outcome
