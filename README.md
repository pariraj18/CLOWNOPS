# 🎮 CLOWNOPS

> Less work. More chaos. Zero chill.
> A real-time multiplayer workplace party game built for **100+ mobile players** with a projector-ready host experience.

\<p align="center">   \<a href="[https://clownops.onrender.com](https://clownops.onrender.com)">\<strong>🚀 Live Demo\</strong>\</a> ·   \<a href="[https://clownops.onrender.com/docs](https://clownops.onrender.com/docs)">\<strong>📚 API Documentation\</strong>\</a>
\</p>

---

## 🌐 Live Deployment

**Play CLOWNOPS:** [https://clownops.onrender.com](https://clownops.onrender.com)

CLOWNOPS is deployed as a **single full-stack application on Render**. The React frontend and FastAPI backend are served through the same domain.

- Frontend: React + Vite
- Backend: FastAPI + Python
- Real-time communication: WebSockets
- API documentation: `/docs`
- Health check: `/health`

---

## 📌 Overview

CLOWNOPS transforms all-hands meetings, offsites, hackathons, and Friday standups into a chaotic multiplayer game show.

A host creates a room using a laptop or projector and receives a unique **6-digit room code**. Participants join instantly from their mobile devices without requiring signups or app installations.

Once the host starts the event, the backend automatically distributes participants into balanced gaming squads, such as:

- Ctrl Freaks
- Bug Slayers
- Chaos Crew
- Debuggers
- No Clue Club
- Meme Machines

Team allocation happens **exactly once**, with no reshuffling after allocation.

---

## ✨ Key Features

### 🎨 Interactive User Interface

- Dark charcoal/navy arcade-inspired design.
- Purple, orange, and lime visual accents.
- Responsive mobile-first player experience.
- Host dashboard and projector-ready experience.

### 👑 Host & Player Management

- Create events with unique 6-digit room codes.
- Join events using a room code and nickname.
- Live lobby updates through WebSockets.
- Session-token-based player reconnection.
- Host-token-based authorization.

### 🔀 Automatic Team Allocation

- Balanced round-robin team distribution.
- Cryptographically shuffled player ordering.
- Team sizes differ by at most one player.
- Teams are allocated only once and remain locked.

### ⚡ Real-Time Multiplayer

- Native FastAPI WebSocket communication.
- Room-isolated broadcasts.
- Private role and clue delivery.
- Heartbeat ping/pong.
- Disconnect tracking.
- Server-controlled round countdown timers.

### 🎯 Four Independent Game Modes

| Game Mode       | Description                                                     | Scoring                                                      |
| --------------- | --------------------------------------------------------------- | ------------------------------------------------------------ |
| Save the Launch | Collaborative team mission with private clues                   | +100 points, +30 fastest squad bonus                         |
| Who Did It?     | Workplace mystery and social deduction with secret Chaos Agents | +40 per accurate vote, +50 if the Chaos Agent fools the room |
| Meme Mayhem     | Anonymous workplace caption contest with crowd voting           | +50 winning caption                                          |
| Chaos Wheel     | Rapid workplace party prompts with host reveal                  | +30 per completed submission                                 |

### 🏆 Live Leaderboards

- Backend-calculated team scores.
- Individual MVP standings.
- Round-by-round score breakdowns.
- Tie-aware dense ranking.

---

## 🏗️ System Architecture

```text
       [ Mobile Players (100+) ]
                   |
                   |
          HTTPS REST + WebSocket
                   |
                   ▼
       [ CLOWNOPS - Render ]
                   |
          ┌────────┴────────┐
          ▼                 ▼
   [ React + Vite ]   [ FastAPI Backend ]
                            |
                    ┌───────┴────────┐
                    ▼                ▼
              REST APIs         WebSockets
                    |
                    ▼
              [ Database ]
```

### Backend as the Source of Truth

The backend controls:

- Team allocation and team locking.
- Round timers and game state.
- Role and clue privacy.
- Duplicate-vote validation.
- Score calculations.
- Real-time event broadcasts.

### Room & Secret Isolation

Private clues in **Save the Launch** and secret Chaos Agent roles in **Who Did It?** are delivered only to the authenticated player through personal API responses or WebSocket messages.

---

## 🛠️ Technology Stack

| Layer                   | Technology                                  |
| ----------------------- | ------------------------------------------- |
| Frontend                | React, Vite, JavaScript                     |
| Styling                 | Tailwind CSS v4                             |
| Routing                 | React Router                                |
| Icons                   | Lucide React                                |
| Backend                 | Python, FastAPI, Uvicorn                    |
| Real-time Communication | Native FastAPI WebSockets                   |
| Validation              | Pydantic                                    |
| ORM                     | SQLAlchemy                                  |
| Database                | MySQL / SQLite (depending on configuration) |
| Migrations              | Alembic                                     |
| Deployment              | Render                                      |
| Version Control         | Git & GitHub                                |

---

## 📁 Project Structure

```text
CLOWNOPS/
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── hooks/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── styles/
│   │   ├── utils/
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   └── .env.example
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── database/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   │   └── game_engine/
│   │   ├── websocket/
│   │   └── main.py
│   ├── tests/
│   ├── alembic.ini
│   ├── requirements.txt
│   └── .env.example
│
├── Dockerfile
├── render.yaml
├── README.md
└── .gitignore
```

---

## ⚙️ Local Setup Instructions

### Prerequisites

- Python 3.10+
- Node.js and npm
- Git
- MySQL (if using MySQL locally)

### 1. Clone the Repository

```bash
git clone https://github.com/pariraj18/CLOWNOPS.git
cd CLOWNOPS
```

### 2. Backend Setup

```bash
cd backend

python -m venv .venv
```

Activate the virtual environment:

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS/Linux:**

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure environment variables using `backend/.env.example` as a reference.

Example:

```env
APP_ENV=development
DATABASE_URL=sqlite:///./clownops_dev.db
SECRET_KEY=replace-with-a-long-random-secret-key
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
MAX_PLAYERS_PER_EVENT=250
ALLOW_LATE_JOIN_AFTER_ALLOCATION=false
```

Start the backend:

```bash
uvicorn app.main:app --reload --port 8000
```

Backend runs at:

`http://localhost:8000`

API documentation:

`http://localhost:8000/docs`

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open:

`http://localhost:5173`

For local development, configure the frontend API and WebSocket URLs in `frontend/.env`:

```env
VITE_API_BASE_URL=http://localhost:8000
VITE_WS_BASE_URL=ws://localhost:8000
```

---

## 🔌 API Overview

| Method | Endpoint                                           | Purpose                        |
| ------ | -------------------------------------------------- | ------------------------------ |
| GET    | `/health`                                          | Backend health check           |
| POST   | `/api/events`                                      | Create a new event             |
| POST   | `/api/events/join`                                 | Join an event                  |
| POST   | `/api/sessions/reconnect`                          | Reconnect a player session     |
| GET    | `/api/sessions/me`                                 | Fetch current player session   |
| GET    | `/api/events/{room_code}`                          | Get event details              |
| GET    | `/api/events/{room_code}/participants`             | Get participants               |
| POST   | `/api/events/{room_code}/allocate-teams`           | Allocate teams                 |
| POST   | `/api/events/{room_code}/start`                    | Start event                    |
| POST   | `/api/events/{room_code}/rounds/start`             | Start a game round             |
| GET    | `/api/rounds/{round_id}/me`                        | Get private player round state |
| POST   | `/api/rounds/{round_id}/submit`                    | Submit an answer               |
| POST   | `/api/rounds/{round_id}/vote`                      | Submit a vote                  |
| POST   | `/api/events/{room_code}/rounds/{round_id}/voting` | Open voting                    |
| POST   | `/api/events/{room_code}/rounds/{round_id}/reveal` | Reveal submissions             |
| POST   | `/api/events/{room_code}/rounds/{round_id}/end`    | End a round                    |
| GET    | `/api/rounds/{round_id}/results`                   | Get round results              |
| GET    | `/api/events/{room_code}/leaderboard`              | Get leaderboard                |
| GET    | `/api/events/{room_code}/scores/teams`             | Get team scores                |
| GET    | `/api/events/{room_code}/scores/players`           | Get individual scores          |

For the complete interactive API reference, visit:

[**https://clownops.onrender.com/docs**](https://clownops.onrender.com/docs)

---

## 🔄 WebSocket Communication

WebSocket communication enables real-time updates between the backend, host, and players.

Connection format:

```text
ws://<host>/ws/{room_code}?role=host|player&token=<token>
```

For production, use `wss://`:

```text
wss://clownops.onrender.com/ws/{room_code}?role=host|player&token=<token>
```

### Server-to-Client Events

- `connected`
- `lobby_updated`
- `teams_allocated`
- `round_started`
- `private_role`
- `round_updated`
- `round_timer`
- `round_timer_expired`
- `round_ended`
- `event_finished`
- `error`

### Heartbeat

Client sends:

```json
{
  "type": "ping"
}
```

Server responds:

```json
{
  "type": "pong"
}
```

---

## 🧪 Testing

### Backend Tests

Run from the repository root:

```bash
backend\.venv\Scripts\pytest.exe backend\tests -v
```

Or activate the backend virtual environment and run:

```bash
pytest backend/tests -v
```

### Frontend Production Build

```bash
cd frontend
npm install
npm run build
```

---

## 🚀 Deployment

CLOWNOPS is deployed on **Render using Docker**, serving both the React frontend and FastAPI backend through one application URL.

### Deployment Configuration

- **Platform:** Render
- **Source:** GitHub repository
- **Branch:** `main`
- **Runtime:** Docker
- **Dockerfile:** Repository root
- **Frontend Build:** Vite production build
- **Backend Server:** Uvicorn + FastAPI

### Live Links

| Resource          | URL                                                                            |
| ----------------- | ------------------------------------------------------------------------------ |
| Live Application  | [https://clownops.onrender.com](https://clownops.onrender.com)                 |
| API Documentation | [https://clownops.onrender.com/docs](https://clownops.onrender.com/docs)       |
| Health Check      | [https://clownops.onrender.com/health](https://clownops.onrender.com/health)   |
| GitHub Repository | [https://github.com/pariraj18/CLOWNOPS](https://github.com/pariraj18/CLOWNOPS) |

---

## ⚠️ Known MVP Limitations

- **Nickname-based sessions:** Players join with a room code and nickname; there are no password/OAuth accounts.
- **Session persistence:** A session token stored in local storage restores identity in the same browser, not automatically across different devices.
- **Single-instance WebSocket hub:** WebSocket connections are managed in application memory. Multi-instance scaling would require shared messaging such as Redis pub/sub.
- **Load testing:** The automated 105-player concurrent simulation runs in-process. Real-world performance with 100+ participants depends on the deployed database, hosting resources, and network conditions.

---

## 👩‍💻 Author

**Pari Raj**
B.Tech CSE (Artificial Intelligence & Machine Learning)

- GitHub: [https://github.com/pariraj18](https://github.com/pariraj18)
- LinkedIn: [https://linkedin.com/in/pari-raj-996854324](https://linkedin.com/in/pari-raj-996854324)

---

\<p align="center">
&#x20; \*\*CLOWNOPS — Less work. More chaos. Zero chill.\*\* 🎮
\</p>

    


