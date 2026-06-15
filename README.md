# Unified Campus Intelligence Dashboard with AI Assistant

A full-stack campus dashboard built with **React.js** and **Python FastAPI**. Students can register/login and then ask an AI assistant natural-language questions about library books, cafeteria menu, campus events, and academic policies.

The project follows the problem statement architecture: the dashboard does **not** combine every campus source into one giant database. Instead, every campus domain runs as an independent MCP-style server, and the FastAPI backend gateway routes the authenticated student's query to the correct source server.

**Deployed Application link** - [https://unified-dashboard-virid.vercel.app](url)

## Main Features

- Student registration and login
- JWT-based authentication
- Protected dashboard routes
- Protected AI chat endpoint
- React.js frontend with login/register screen
- Python FastAPI backend gateway
- Independent MCP-style source servers:
  - Library server
  - Cafeteria server
  - Events server
  - Academics server
- Groq Llama API integration for AI routing and answer generation
- Rule-based fallback router if no LLM API key is configured
- Docker Compose setup for local testing

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React.js + Vite |
| Backend Gateway | Python FastAPI |
| Authentication | JWT Bearer Token |
| Password Hashing | Passlib + bcrypt |
| Auth Database | SQLite |
| AI Integration | Groq API using `llama-3.3-70b-versatile` |
| Source Servers | Python FastAPI MCP-style servers |
| Local Deployment | Docker Compose or manual terminals |
| Production Deployment | Vercel frontend + Render/Railway backend services |

## System Architecture

```
Student Browser
    |
    v
React.js Frontend
    |
    |-- Register / Login
    |-- Stores JWT in localStorage
    |-- Sends Bearer token with protected requests
    v
FastAPI Backend Gateway
    |
    |-- Auth API
    |-- Protected Dashboard API
    |-- Protected Chat API
    |-- AI Router / Groq Llama API
    |
    |---------- Library MCP-style Server
    |---------- Cafeteria MCP-style Server
    |---------- Events MCP-style Server
    |---------- Academics MCP-style Server
```

## Authentication Flow

```
1. Student registers or logs in from React frontend.
2. FastAPI validates credentials.
3. Passwords are stored as bcrypt hashes in SQLite.
4. Backend returns a JWT access token.
5. Frontend stores the token in localStorage.
6. Every dashboard/chat request sends:
   Authorization: Bearer <token>
7. Backend verifies the token before allowing access.
```

## Project Structure

```
campus-intelligence-dashboard/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── auth_routes.py
│   │   │   ├── chat_routes.py
│   │   │   └── dashboard_routes.py
│   │   ├── auth/
│   │   │   ├── dependencies.py
│   │   │   └── security.py
│   │   ├── ai/
│   │   │   ├── prompts.py
│   │   │   └── router.py
│   │   ├── mcp_clients/
│   │   │   ├── base_client.py
│   │   │   └── registry.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── main.py
│   │   └── schemas.py
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   │   ├── AuthPage.jsx
│   │   │   └── Dashboard.jsx
│   │   ├── services/
│   │   │   └── api.js
│   │   ├── styles/
│   │   │   └── index.css
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   └── Dockerfile
│
├── mcp_servers/
│   ├── library_server/
│   ├── cafeteria_server/
│   ├── events_server/
│   └── academics_server/
│
├── docker-compose.yml
├── .env.example
└── README.md
```

## AI Integration

The project uses Groq's hosted open-weight Llama model:

```
llama-3.3-70b-versatile
```

The app still works without a Groq API key. If `GROQ_API_KEY` is empty, the backend uses a deterministic rule-based router so your local demo does not break.

## Local Setup Option 1: Docker Compose

### 1. Install Docker Desktop

Install Docker Desktop and make sure these commands work:

```bash
docker --version
docker compose version
```

### 2. Create `.env`

From the project root:

```bash
cp .env.example .env
```

Edit `.env`:

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile
JWT_SECRET_KEY=change-this-jwt-secret-key-for-production
ACCESS_TOKEN_EXPIRE_MINUTES=1440
DATABASE_URL=sqlite:///./data/campus_auth.db
```

For local testing, you can leave `GROQ_API_KEY` empty. The fallback router will still work.

### 3. Run all services

```bash
docker compose up --build
```

Open:

```
Frontend: http://localhost:5173
Backend API Docs: http://localhost:8000/docs
```

### 4. Test the app

1. Open `http://localhost:5173`.
2. Click `Register`.
3. Create a student account.
4. You will be redirected to the protected dashboard.
5. Ask the AI assistant sample questions.

Sample questions:

```
Is Introduction to Algorithms available in the library?
```

```
What is today's cafeteria menu?
```

```
Is there any AI workshop tomorrow?
```

```
What is the attendance rule?
```

## Local Setup Option 2: Manual Terminals

Use this if Docker is not installed.

### Terminal 1: Library Server

```bash
cd mcp_servers/library_server
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn server:app --host 0.0.0.0 --port 8011
```

### Terminal 2: Cafeteria Server

```bash
cd mcp_servers/cafeteria_server
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn server:app --host 0.0.0.0 --port 8012
```

### Terminal 3: Events Server

```bash
cd mcp_servers/events_server
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn server:app --host 0.0.0.0 --port 8013
```

### Terminal 4: Academics Server

```bash
cd mcp_servers/academics_server
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn server:app --host 0.0.0.0 --port 8014
```

### Terminal 5: Backend Gateway

```bash
cd backend
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Terminal 6: Frontend

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Open:

```
http://localhost:5173
```

## API Testing

### Register

```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"name":"Ravi Yadav","email":"ravi@example.com","password":"student123"}'
```

Copy the returned `access_token`.

### Login

```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"ravi@example.com","password":"student123"}'
```

### Get Current User

```bash
curl http://localhost:8000/api/auth/me \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Protected Chat API

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{"message":"What is today cafeteria menu?"}'
```

### Protected Dashboard Summary API

```bash
curl http://localhost:8000/api/dashboard/summary \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## Important Environment Variables

### Backend

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile
LIBRARY_SERVER_URL=http://localhost:8011
CAFETERIA_SERVER_URL=http://localhost:8012
EVENTS_SERVER_URL=http://localhost:8013
ACADEMICS_SERVER_URL=http://localhost:8014
FRONTEND_ORIGIN=http://localhost:5173
JWT_SECRET_KEY=replace-with-a-long-random-secret
ACCESS_TOKEN_EXPIRE_MINUTES=1440
DATABASE_URL=sqlite:///./data/campus_auth.db
```

### Frontend

```env
VITE_API_BASE_URL=http://localhost:8000
```

## Deployment Plan

Deploy these as separate services:

| Component | Suggested Platform |
|---|---|
| React Frontend | Vercel |
| FastAPI Backend Gateway | Render / Railway |
| Library Server | Render / Railway |
| Cafeteria Server | Render / Railway |
| Events Server | Render / Railway |
| Academics Server | Render / Railway |

### Backend Deployment Environment Variables

Set these in Render/Railway for the backend gateway:

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile
LIBRARY_SERVER_URL=https://your-library-server-url
CAFETERIA_SERVER_URL=https://your-cafeteria-server-url
EVENTS_SERVER_URL=https://your-events-server-url
ACADEMICS_SERVER_URL=https://your-academics-server-url
FRONTEND_ORIGIN=https://your-frontend-url
JWT_SECRET_KEY=replace-this-with-a-very-long-random-secret
ACCESS_TOKEN_EXPIRE_MINUTES=1440
DATABASE_URL=sqlite:///./data/campus_auth.db
```

For a real production app, use PostgreSQL instead of SQLite because deployed containers may lose local files after redeploys. SQLite is fine for local demo and college project demonstration.

### Frontend Deployment Environment Variable

Set this in Vercel:

```env
VITE_API_BASE_URL=https://your-backend-gateway-url
```

Then deploy the `frontend` folder.

### Backend Deploy Command

For Render/Railway, use:

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

### Source Server Deploy Commands

For each source server, use its folder and run:

```bash
uvicorn server:app --host 0.0.0.0 --port $PORT
```

## Notes for Demo Video

Show this sequence:

1. Register a student account.
2. Login/logout once.
3. Open protected dashboard.
4. Ask a library question.
5. Ask a cafeteria question.
6. Ask an events question.
7. Ask an academic policy question.
8. Ask a multi-source question like:

```
Is there a workshop tomorrow and what is available for lunch?
```

9. Briefly explain that each data source is independent and the backend only routes queries.

## Security Notes

- Passwords are never stored directly; they are hashed with bcrypt.
- JWT tokens protect dashboard and chat APIs.
- `JWT_SECRET_KEY` must be changed before deployment.
- For production, prefer HTTPS and a persistent PostgreSQL database.
