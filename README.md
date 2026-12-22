# KindCircle

Connect • Care • Contribute — a humanitarian social networking and public-health awareness platform.
United International University · CSE 3422 Software Engineering Lab.

- Plan, task split and requirement coverage: [plan.md](plan.md)
- Jira backlog (CSV import): [jira-backlog.csv](jira-backlog.csv)
- **How to push your work:** [docs/GIT-GUIDE.md](docs/GIT-GUIDE.md)
- **Your tasks this sprint:** [docs/sprints/](docs/sprints/) · project status: [docs/STATUS.md](docs/STATUS.md)

**Stack:** React 18 + Vite · FastAPI · MySQL 8 · Leaflet · WebSocket

**Team:** Bahar Shahriyar (lead/DevOps) · Sumaiya Sadika (frontend) · Urbashi Biswas (frontend) · Safyal Muznabin Ratul (backend) · Sadek Hossain Rifat (database)

Branching: `feature/KC-<n>-<slug>` → PR → review → `main`. Commit messages start with the Jira key.

## What is KindCircle?
KindCircle is a social network for neighbours that also helps with public health. People share news and photos, find blood donors quickly, and see local health alerts on a map. Your exact location is never shown, and your phone number stays hidden unless you choose to share it.

**Working now:** accounts and logins, profiles with blood group and district, a community feed with photos and video, votes, comments, reporting, and a moderator queue.
**Coming next:** blood requests, chat and notifications, the map and health dashboard, campaigns.

| Phone | Desktop |
|---|---|
| ![Home page on a phone](docs/img/home-phone.png) | ![Home page on a desktop](docs/img/home-desktop.png) |

## Run it locally

```bash
cp .env.example .env        # then change the passwords
docker compose up --build   # MySQL + API on http://localhost:8000/health

cd frontend
cp .env.example .env
npm install && npm run dev  # http://localhost:5173
```
