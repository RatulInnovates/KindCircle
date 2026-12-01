# Git guide: how to push your sprint work

This applies to all five of us, every sprint. Your sprint file in `docs/sprints/` tells you **what** to build. This guide tells you **how** to get it into GitHub.

Repo: https://github.com/RatulInnovates/KindCircle (public)
Jira: https://bscse-team-gevtns82.atlassian.net/jira/software/projects/KC/boards/1

---

## A. One-time setup (do this once per laptop)

1. **Install Git** from https://git-scm.com/download/win and keep the default options. VS Code works fine as an editor.
2. **Accept the GitHub invite.** Ratul (the repo owner) invites you, and the invite arrives by email and at https://github.com/notifications. You can't push until you accept it.
3. **Tell Git who you are.** Use the same email as your GitHub account, otherwise your commits won't count as yours on GitHub:
   ```bash
   git config --global user.name "Your Name"
   git config --global user.email "you@example.com"
   git config --global pull.rebase false
   ```
4. **Clone the repo:**
   ```bash
   cd D:/Projects            # any folder you like
   git clone https://github.com/RatulInnovates/KindCircle.git
   cd KindCircle
   ```
   The first push opens a browser window to sign in to GitHub. Approve it once and Git remembers you.

---

## B. Every task, every time (the loop)

There is **one branch per Jira story**. Never commit directly on `main`.

### 1. Start from a fresh `main`
```bash
git checkout main
git pull origin main
```

### 2. Create your branch
Name it `feature/KC-<number>-<short-slug>`. Your sprint file gives you the exact name.
```bash
git checkout -b feature/KC-13-social-wireframes
```
In Jira, drag your story to **In Progress**.

### 3. Work and commit small
Only change files in **your** area (see section D). Check what changed, then commit:
```bash
git status
git add docs/design/social-wireframes.md docs/design/img/
git commit -m "KC-13: add feed and profile wireframes"
```
- Commit messages always start with the Jira key, then a short imperative sentence.
- Commit every time a piece works, not once at the end. The history is our contribution evidence (Requirement 9).
- Avoid `git add .` unless you've checked `git status` first. Never commit `.env`, passwords or `node_modules/`.

### 4. Push your branch
```bash
git push -u origin feature/KC-13-social-wireframes
```
After the first push, a plain `git push` is enough.

### 5. Open a Pull Request (PR)
1. On GitHub, click **Compare & pull request**. Base: `main`, compare: your branch.
2. Use `KC-13: <story title>` as the title. The template asks for the Jira key, what changed, how to test, and a checklist. Fill it in.
3. **Reviewers:** add Bahar. If Bahar wrote the PR, add the person whose area it touches (for example Ratul for the API contract).
4. In Jira, move the story to **In Review** and paste the PR link in a comment.

### 6. Respond to the review
Fix the comments on the **same branch**, then commit and push again. The PR updates by itself:
```bash
git add <files>
git commit -m "KC-13: address review comments"
git push
```

### 7. Merge
- After it's approved, the **author** merges. Use **Create a merge commit**, not squash, so everyone's individual commits stay in history.
- Click **Delete branch** on GitHub, then clean up locally:
  ```bash
  git checkout main
  git pull origin main
  git branch -d feature/KC-13-social-wireframes
  ```
- In Jira, move the story to **Done**.

---

## C. When `main` moved while you were working (conflicts)

If GitHub says *"This branch has conflicts"*, or you just want the latest `main`:
```bash
git checkout feature/KC-13-social-wireframes
git pull origin main          # merges main into your branch
```
- If Git reports conflicts, open the listed files and look for `<<<<<<<`, `=======` and `>>>>>>>`. Keep the right lines and delete the markers. VS Code has "Accept Current / Incoming / Both" buttons.
- Then finish the merge:
  ```bash
  git add <fixed files>
  git commit -m "KC-13: merge main"
  git push
  ```
- If the conflict is in **someone else's** file, ask them before choosing. Don't guess.

---

## D. Who touches which folders

| Member | Main folders | Notes |
|---|---|---|
| Bahar (lead/DevOps) | `.github/`, `docs/srs.md`, `docs/test-report.md`, `postman/`, `docker-compose.yml`, `e2e/` | Reviews all cross-layer PRs |
| Sumaiya (frontend A) | `frontend/src/` (auth, feed, profile, posts, activity, campaigns), `docs/design/` | Owns the design tokens |
| Urbashi (frontend B) | `frontend/src/` (blood, maps, charts, chat, notifications, moderation, admin), `docs/design/` | Reuses Sumaiya's tokens |
| Ratul (backend) | `backend/`, `docs/api-contract.yaml` | Contract changes go in their own PR first |
| Sadek (database) | `db/` (schema, migrations, seeds, ER diagram) | All DB changes go through Sadek's migrations |

Sumaiya and Urbashi both work inside `frontend/`. Keep to your own feature folders (`src/features/<feature>/`) and agree before editing shared files such as the router, the layout or `package.json`.

---

## E. Using Claude (Opus / Sonnet) for your task

- **Opus** is for planning and design: SRS, wireframes, ER/API design, and tricky logic such as the points ledger.
- **Sonnet** is for writing code, tests and config.
- Open Claude Code in the repo folder. It reads `CLAUDE.md` automatically and knows the project. Say, for example, *"I'm Sumaiya, do my part of Sprint 2 (KC-17)"*.
- You own what it writes. Read every change before you commit, and be able to explain it at the demo.

---

## F. Quick fixes

| Problem | Fix |
|---|---|
| Committed on `main` by mistake (not pushed) | `git branch feature/KC-xx-slug` then `git reset --hard origin/main` then `git checkout feature/KC-xx-slug` |
| Wrong last commit message (not pushed) | `git commit --amend -m "KC-xx: correct message"` |
| `rejected ... fetch first` on push | `git pull origin <your-branch>` then `git push` |
| `Permission denied` / 403 | You haven't accepted the GitHub invite, or you're signed in with another account |
| Want to throw away local changes to one file | `git restore <file>` |

---

## G. Taking your files from a handoff branch

Sometimes Claude drafts a whole sprint at once and puts it on a branch called `sprint/NN-handoff`. That branch is **never merged**. Each of you copies only your own files from it onto your own feature branch, so your commits come from your account.

```bash
git checkout main && git pull origin main
git checkout -b feature/KC-16-er-diagram          # your branch from the sprint file
git fetch origin sprint/01-handoff                # download the drafts (this changes nothing in your folder)
git checkout origin/sprint/01-handoff -- db/er-diagram.md   # copy just your file(s)
# read the file, edit it, make it yours
git add db/er-diagram.md
git commit -m "KC-16: add ER diagram for core and social tables"
git push -u origin feature/KC-16-er-diagram
```

- The `--` matters: it means "copy these files", not "switch branch". You stay on your own branch.
- To commit in steps, run the `git checkout origin/... -- <file>` line once per file and commit in between.
- Never open a PR from the handoff branch itself, and never copy someone else's files.
- Check the commit is yours with `git log -1 --format="%an <%ae>"`. It should show your own name and GitHub email (section A step 3).
