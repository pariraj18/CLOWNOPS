# CLOWNOPS

> **Less work. More chaos. Zero chill.**  
> Real-time multiplayer workplace party game built for **100+ mobile players** and a **projector-ready host console**.

---

## Overview

**CLOWNOPS** turns all-hands meetings, offsites, hackathons, and Friday standups into a chaotic multiplayer game show. A host creates a room on a laptop/projector, generates a unique **6-digit room code**, and participants join instantly from their phones—no signups or app installs required.

Once the host starts the event, the backend **automatically distributes players into balanced, funny gaming squads** (e.g., *Ctrl Freaks*, *Bug Slayers*, *Chaos Crew*, *Debuggers*, *No Clue Club*, *Meme Machines*) **exactly once** with zero reshuffles.

---

## Features

- **Landing Page & Responsive UI**: Dark charcoal/navy arcade aesthetic with purple, orange, and lime accents, mobile-first player views, and projector mode for hosts.
- **Host & Player Flow**: 6-digit room code creation, live lobby updates, session-token reconnection across page reloads, and strict host-token authorization.
- **Automatic One-Time Team Allocation**: Cryptographically shuffled round-robin distribution guarantees team sizes differ by at most 1, locked permanently at event start (`POST /api/events/{room_code}/start`).
- **Native FastAPI WebSockets**: Room-isolated broadcasts, private role/clue delivery, heartbeat `ping`/`pong`, disconnect tracking, and server-controlled round countdown timers.
- **Four Independent Game Modes**:
  1. **Save the Launch** — Collaborative team mission with private clues per teammate (`+100` pts, `+30` fastest squad bonus).
  2. **Who Did It?** — Workplace mystery social deduction with secret Chaos Agents (`+40` per accurate vote, `+50` if Chaos Agent fools the room).
  3. **Meme Mayhem** — Anonymous workplace caption contest with crowd voting (`+50` winning caption; self-voting blocked).
  4. **Chaos Wheel** — Server-picked rapid workplace party prompts with host reveal (`+30` per completed submission).
- **Real-Time Scoring & Leaderboards**: Backend-calculated team scores, individual MVP standings, round-by-round breakdowns, and tie-aware dense ranking.

---

## Screenshots

> Add captured screenshots before submission:
> - `docs/screenshots/landing-page.png` — Landing Page (`Your Office. Your Team. Total Chaos.`)
> - `docs/screenshots/host-projector.png` — Host Dashboard & Projector Mode
> - `docs/screenshots/player-mobile.png` — Mobile Player Arena & Private Clue View
> - `docs/screenshots/leaderboard.png` — Live Squad & MVP Standings

---

## Architecture

```text
[ Mobile Players (100+) ] ──┐
                            ├── HTTPS REST + WS (/ws/{room_code}) ──▶ [ FastAPI Backend (Render) ]
[ Host / Projector ] ───────┘                                                │
                                                                    SQLAlchemy ORM
                                                                             ▼
                                                                   [ Managed MySQL DB ]
```

- **Backend as Single Source of Truth**: Timers, team locks, role secrecy, duplicate-vote checks, and score calculations are enforced server-side.
- **Room & Secret Isolation**: Private clues (`Save the Launch`) and `Chaos Agent` flags (`Who Did It?`) are stored in `player_roles` and returned only to the authenticated player's `/api/rounds/{id}/me` or personal WebSocket channel.

---

## Technology Stack

| Layer | Technology |
| --- | --- |
| Frontend | React, Vite, JavaScript, Tailwind CSS v4, React Router, Lucide Icons |
| Backend | Python, FastAPI, Uvicorn, Native FastAPI WebSockets, Pydantic |
| Database | MySQL 8+ (SQLAlchemy ORM + Alembic migrations; SQLite supported for local tests) |
| Deployment | Vercel (Frontend), Render (Backend), Managed MySQL Provider |

---

## Folder Structure

```text
CLOWNOPS/
  frontend/
    src/
      components/
      hooks/
      pages/
      services/
      styles/
      utils/
      App.jsx
      main.jsx
    .env.example
    vercel.json
    package.json
  backend/
    app/
      api/
      core/
      database/
      models/
      schemas/
      services/
        game_engine/
      websocket/
      main.py
    tests/
    alembic.ini
    requirements.txt
    .env.example
  database/
    migrations/
    schema.sql
  render.yaml
  README.md
  .gitignore
```

---

## Setup Instructions

### 1. Environment Variables

**Backend (`backend/.env`):** copy from `backend/.env.example`:
```env
APP_ENV=development
DATABASE_URL=mysql+pymysql://clownops_user:strong_password@localhost:3306/clownops
SECRET_KEY=replace-with-a-long-random-secret-key
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
MAX_PLAYERS_PER_EVENT=250
ALLOW_LATE_JOIN_AFTER_ALLOCATION=false
```
*(For quick local dev without MySQL running, `backend/.env.example` defaults `DATABASE_URL` to `sqlite:///./clownops_dev.db`.)*

**Frontend (`frontend/.env`):** copy from `frontend/.env.example`:
```env
VITE_API_BASE_URL=http://localhost:8000
VITE_WS_BASE_URL=ws://localhost:8000
```

### 2. Database Setup (MySQL + Migrations)

Run the DDL script on your MySQL 8+ instance:
```bash
mysql -u root -p < database/schema.sql
```
Or run Alembic migrations from `backend/`:
```bash
cd backend
alembic upgrade head
```

### 3. Running Backend & Frontend Locally

**Backend:**
```bash
cd backend
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser.

---

## API Overview

| Method | Endpoint | Auth | Purpose |
| --- | --- | --- | --- |
| `GET` | `/health` | Public | Health check for Render |
| `POST` | `/api/events` | Public | Create event, return 6-digit `room_code` + `host_token` |
| `POST` | `/api/events/join` | Public | Join lobby with `room_code` + `nickname`, return `session_token` |
| `POST` | `/api/sessions/reconnect` | Token | Restore player session & team after refresh/disconnect |
| `GET` | `/api/sessions/me` | `X-Player-Token` | Fetch current player & assigned team |
| `GET` | `/api/events/{room_code}` | Public | Get event status, participants, and locked teams |
| `POST` | `/api/events/{room_code}/start` | `X-Host-Token` | Start event and allocate balanced teams **once** |
| `POST` | `/api/events/{room_code}/rounds/start` | `X-Host-Token` | Launch a round (`save_the_launch`, `who_did_it`, `meme_mayhem`, `chaos_wheel`) |
| `GET` | `/api/rounds/{round_id}/me` | `X-Player-Token` | Fetch player's private clue / role & submission/vote flags |
| `POST` | `/api/rounds/{round_id}/submit` | `X-Player-Token` | Submit team fix (`save_the_launch`) or individual entry |
| `POST` | `/api/rounds/{round_id}/vote` | `X-Player-Token` | Cast validated vote (`who_did_it` or `meme_mayhem`) |
| `POST` | `/api/events/{room_code}/rounds/{round_id}/voting` | `X-Host-Token` | Open caption voting phase in `meme_mayhem` |
| `POST` | `/api/events/{room_code}/rounds/{round_id}/reveal` | `X-Host-Token` | Reveal submissions on projector in `chaos_wheel` |
| `POST` | `/api/events/{room_code}/rounds/{round_id}/end` | `X-Host-Token` | End round, calculate scores, broadcast results |
| `GET` | `/api/events/{room_code}/leaderboard` | Public | Team scores, player scores, and round breakdown |

---

## WebSocket Overview

Connect to:
```text
ws://<backend-host>/ws/{room_code}?role=host|player&token=<host_or_session_token>
```

- **Server → Client events**: `connected`, `lobby_updated`, `teams_allocated`, `round_started`, `private_role` (unicast only), `round_updated`, `round_timer`, `round_timer_expired`, `round_ended`, `event_finished`, `error`.
- **Client → Server heartbeat**: `{"type": "ping"}` → responds with `{"type": "pong"}`.

---

## Testing Instructions

**Backend tests (API, security, WebSockets, and 105-player load simulation):**
```bash
backend\.venv\Scripts\pytest.exe backend\tests -v
```

**Frontend production build check:**
```bash
cd frontend
npm run build
```

---

## Deployment Instructions

### Backend on Render
1. Push repository to GitHub.
2. Create a **Render Web Service** (or use `render.yaml` Blueprint) with Root Directory `backend`.
3. Build command: `pip install -r requirements.txt`
4. Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Set environment variables:
   - `APP_ENV=production`
   - `DATABASE_URL=mysql+pymysql://<user>:<password>@<mysql-host>:<port>/<db>`
   - `SECRET_KEY=<strong-random-string>`
   - `CORS_ORIGINS=https://<your-vercel-domain>.vercel.app`

### Frontend on Vercel
1. Import the GitHub repository in **Vercel** with Root Directory `frontend`.
2. Framework preset: **Vite** (`frontend/vercel.json` handles SPA route rewrites).
3. Set environment variables:
   - `VITE_API_BASE_URL=https://<your-render-service>.onrender.com`
   - `VITE_WS_BASE_URL=wss://<your-render-service>.onrender.com`

---

## Known MVP Limitations

- **Nickname-based player sessions**: Players join with a 6-digit room code + nickname without password/OAuth accounts; `session_token` in `localStorage` restores identity on the same browser, not across different devices.
- **Single-instance WebSocket hub**: `RoomConnectionManager` keeps WebSocket references in memory for a single FastAPI worker (`--workers 1`), which aligns with the MVP constraint (no Redis pub/sub).
- **Load test environment**: The automated 105-player concurrent load test runs in-process against FastAPI + SQLite; real-world MySQL + network latency should be verified against your target Render/MySQL tier before a live 100+ person event.
