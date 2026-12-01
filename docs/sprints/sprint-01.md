# Sprint 1: Repo Audit & Requirements

**Jira sprint id:** 2 · **Epic:** KC-1 · **Dates:** 2026-11-23 → **2026-12-03** (extended from Nov 28)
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

## Your draft is ready (added 2026-12-01)

Claude drafted every deliverable together, so the names already match across the SRS, the API contract and the ER diagram. The drafts are on the branch **`sprint/01-handoff`**. That branch is never merged. Each of you copies **only your own files** onto your own feature branch and commits them from your own account, so the work counts as yours. The steps are in [GIT-GUIDE.md section G](../GIT-GUIDE.md#g-taking-your-files-from-a-handoff-branch).

Before you commit, **read your files and change anything you disagree with.** You present this at the demo. The commands in each section below already include the copy step.

| Member | Files to copy from `sprint/01-handoff` |
|---|---|
| Bahar | `docs/srs.md` |
| Sumaiya | `docs/design/tokens.md`, `docs/design/social-wireframes.md`, `docs/design/img/social-*.svg` |
| Urbashi | `docs/design/blood-map-dashboard-wireframes.md`, `docs/design/img/blood-*.svg` |
| Ratul | `docs/api-contract.yaml` |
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

## Definition of done (Sprint 1)
- [ ] All 5 PRs merged into `main` with at least one approval each
- [ ] Jira KC-11 … KC-16 are in Done
- [ ] Entity names agree between `api-contract.yaml` and `er-diagram.md`
- [ ] `docs/STATUS.md` updated with the sprint outcome
