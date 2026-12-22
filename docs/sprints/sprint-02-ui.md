# Sprint 2 extra: website visual upgrade

**Why:** the site worked but looked empty. This adds a welcome page, a proper frame with icons and a logo, real numbers and some sample data.
**Jira:** no new cards. The commits use `KC-4` (the social epic). Add cards if your team wants them.
**How to push:** [docs/GIT-GUIDE.md](../GIT-GUIDE.md) section G. The drafts are on `sprint/02-ui-handoff` (PR #32, never merged), and CI passes on the whole set.

**Before you start:** run `git config user.name` and `git config user.email` so your commits are linked to your GitHub account. Use Git Bash, and always start with `git checkout main && git pull`.

## Who does what

| Member | Branch | Files |
|---|---|---|
| Sumaiya | `feature/KC-4-landing-page` | `frontend/src/features/home`, `frontend/src/features/feed/FeedPage.jsx` |
| Urbashi | `feature/KC-4-app-shell` | `frontend/src/components/Layout.jsx`, `frontend/src/components/icons.jsx`, `frontend/src/components/shell.css`, `frontend/src/pages/Placeholder.jsx` |
| Ratul | `feature/KC-4-community-stats` | `backend/app/modules/stats`, `backend/tests/test_stats.py`, `docs/api-contract.yaml` |
| Sadek | `feature/KC-4-sample-data` | `db/seeds/seed.py` |
| Bahar | `feature/KC-4-readme-intro` | `README.md`, `docs/img` |

No two people touch the same file, so the five can be pushed and merged **in any order**. The welcome page asks the server for the numbers, and simply hides them until Ratul's part is merged. Bahar should go last so the screenshots show the finished site.

## Sumaiya: add landing page for visitors

A welcome page for visitors who are not logged in: a hero with an illustration and two buttons, three live numbers (members, posts, blood donors), four feature cards, a three-step "how it works" and a privacy promise. Logged-in people still see the feed. The numbers hide themselves if the server doesn't answer.

**Done when:** Open the site logged out: you see the welcome page, then the latest posts. Log in: you see the feed as before. Check it on a phone width too.
**Reviewers:** Urbashi, Ratul.

```bash
git checkout main && git pull
git checkout -b feature/KC-4-landing-page
git fetch origin
git checkout origin/sprint/02-ui-handoff -- frontend/src/features/home frontend/src/features/feed/FeedPage.jsx
git commit -am "KC-4: add landing page for visitors"
git push -u origin feature/KC-4-landing-page
```

## Urbashi: add logo, nav icons, footer and friendly empty pages

The frame around every page: the KindCircle logo (top on phones, in the sidebar on desktop), an icon on each tab, a footer with the team, and proper "coming soon" pages for Blood, Map and Chat with an icon and a sentence each.

**Done when:** Click through every tab on a phone width and a desktop width. There must be no sideways scrolling.
**Reviewers:** Sumaiya, Bahar.

```bash
git checkout main && git pull
git checkout -b feature/KC-4-app-shell
git fetch origin
git checkout origin/sprint/02-ui-handoff -- frontend/src/components/Layout.jsx frontend/src/components/icons.jsx frontend/src/components/shell.css frontend/src/pages/Placeholder.jsx
git commit -am "KC-4: add logo, nav icons, footer and friendly empty pages"
git push -u origin feature/KC-4-app-shell
```

## Ratul: add public community numbers endpoint

`GET /api/v1/stats` returns how many members, posts and blood donors there are, for the welcome page. It returns counts only, nothing about any person. It is also added to the API contract.

**Done when:** `pytest` passes, and `/api/v1/stats` shows in `/docs`.
**Reviewers:** Sadek, Bahar.

```bash
git checkout main && git pull
git checkout -b feature/KC-4-community-stats
git fetch origin
git checkout origin/sprint/02-ui-handoff -- backend/app/modules/stats backend/tests/test_stats.py docs/api-contract.yaml
git commit -am "KC-4: add public community numbers endpoint"
git push -u origin feature/KC-4-community-stats
```

## Sadek: add sample donors, posts and comments to the seed

The seed script now also adds four sample donors (with blood group and district), three posts and two comments, so a fresh Docker setup doesn't show an empty site. It checks before each insert, so running it twice adds nothing new.

**Done when:** On an empty MySQL: `alembic upgrade head`, run the seed twice, and the counts stay the same.
**Reviewers:** Ratul, Bahar.

```bash
git checkout main && git pull
git checkout -b feature/KC-4-sample-data
git fetch origin
git checkout origin/sprint/02-ui-handoff -- db/seeds/seed.py
git commit -am "KC-4: add sample donors, posts and comments to the seed"
git push -u origin feature/KC-4-sample-data
```

## Bahar: add project intro and screenshots to the README

A plain-words "What is KindCircle?" section at the top of the README, with what works now, what comes next and two screenshots (phone and desktop). Retake the screenshots after the other four are merged, if the site looks different.

**Done when:** The README renders on GitHub with both pictures.
**Reviewers:** Sumaiya, Urbashi.

```bash
git checkout main && git pull
git checkout -b feature/KC-4-readme-intro
git fetch origin
git checkout origin/sprint/02-ui-handoff -- README.md docs/img
git commit -am "KC-4: add project intro and screenshots to the README"
git push -u origin feature/KC-4-readme-intro
```

## Definition of done
- [ ] All five pull requests merged, each approved by someone else
- [ ] CI green on each
- [ ] The site looks right on a phone and on a desktop, logged out and logged in

## Not included
Figma designs, if your team has any, aren't used here yet. If someone shares the link, the pages can be matched to them.
