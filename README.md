# 💬 MessageApp

A full-stack, real-time messaging application built with **FastAPI**, **Vue 3**, **PostgreSQL**, and **Redis**. Features end-to-end encryption for messages, WebSocket-based live chat, a friends system, and emoji reactions.

---

## Tech Stack

| Layer | Technology |
|---|---|
| **Backend** | FastAPI (Python 3.12), SQLAlchemy 2.0, AsyncPG |
| **Frontend** | Vue 3, TypeScript, Tailwind CSS, Vite |
| **Database** | PostgreSQL 16 |
| **Cache / Pub-Sub** | Redis 7 |
| **Auth** | JWT (access + refresh tokens), Argon2 password hashing |
| **Storage** | Cloudinary (avatars) / local fallback |
| **Email** | Mailtrap SMTP (configurable) |
| **Deployment** | Docker + Docker Compose |

---

## Features

- 🔒 **Secure Auth** — Register, login, email verification, password reset, JWT refresh
- 💬 **Real-time Messaging** — WebSocket chat with typing indicators and read receipts
- 🔐 **Encrypted Messages** — Message content is encrypted at rest
- 👥 **Friends System** — Send/accept/reject friend requests, block users
- 😀 **Emoji Reactions** — React to messages with emoji
- 📎 **Attachments** — Image/file upload support via Cloudinary
- 🔔 **Notifications** — In-app notification system
- 🟢 **Presence** — Online/offline status broadcast to friends
- 🐳 **Docker Ready** — One-command local setup

---

## Getting Started

### Prerequisites

- [Docker](https://www.docker.com/) and Docker Compose
- Or: Python 3.12+, Node 20+, PostgreSQL, Redis (for local dev without Docker)

### With Docker (recommended)

```bash
# 1. Clone the repository
git clone https://github.com/adfola/MessageApp.git
cd MessageApp

# 2. Create a .env file for the backend
cp Backend/.env.example Backend/.env
# Edit Backend/.env and fill in your SECRET_KEY, etc.

# 3. Start everything
docker compose up --build
```

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

### Local Development (without Docker)

**Backend:**
```bash
cd Backend
python -m venv .venv
.venv\Scripts\activate       # Windows
# source .venv/bin/activate  # macOS/Linux

pip install -r requirements.txt
cp .env.example .env         # Fill in DATABASE_URL, REDIS_URL, SECRET_KEY

uvicorn main:app --reload
```

**Frontend:**
```bash
cd frontend
pnpm install
pnpm dev
```

---

## Environment Variables

Copy `Backend/.env.example` to `Backend/.env` and update the following:

| Variable | Description |
|---|---|
| `SECRET_KEY` | Random 64-char hex secret (run `python -c "import secrets; print(secrets.token_hex(32))"`) |
| `DATABASE_URL` | PostgreSQL async URL, e.g. `postgresql+asyncpg://user:pass@localhost/dbname` |
| `REDIS_URL` | Redis URL, e.g. `redis://localhost:6379/0` |
| `DEBUG` | `true` for development, `false` for production |
| `CLOUDINARY_*` | Cloudinary credentials for avatar uploads (optional) |
| `MAIL_*` | SMTP credentials for email verification (optional) |

---

## Project Structure

```
MessageApp/
├── Backend/                # FastAPI application
│   ├── app/
│   │   ├── core/           # Config, security, middleware
│   │   ├── db/             # Database & Redis sessions
│   │   ├── features/       # Feature modules (auth, chat, friends, etc.)
│   │   └── websocket/      # WebSocket connection manager
│   ├── main.py             # App entrypoint
│   └── requirements.txt
│
├── frontend/               # Vue 3 application
│   ├── src/
│   │   ├── pages/          # Route-level views
│   │   ├── components/     # Reusable UI components
│   │   └── stores/         # Pinia state stores
│   └── vite.config.ts
│
└── docker-compose.yml      # Full-stack Docker setup
```

---

## API Overview

All endpoints are prefixed with `/api/v1`.

| Group | Endpoints |
|---|---|
| **Auth** | `POST /auth/register`, `/auth/login`, `/auth/refresh`, `/auth/logout` |
| **Users** | `GET /users/me`, `PATCH /users/me`, `POST /users/me/avatar` |
| **Chat** | `POST /chat/message/send`, `GET /chat/messages/{id}`, `GET /chat/list` |
| **Friends** | `POST /friends/request/send`, `GET /friends/list`, `POST /friends/block` |
| **Notifications** | `GET /notifications/`, `POST /notifications/mark-read` |
| **WebSocket** | `ws://host/api/v1/ws?token=<access_token>` |

Interactive docs available at `/docs` when `DEBUG=true`.

---

## License

MIT
