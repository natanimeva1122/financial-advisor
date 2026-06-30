# 💰 Personal Finance AI Advisor

A full-stack web application that lets users upload bank statements, automatically categorises every transaction with ML, visualises spending with interactive charts, detects unusual charges, and provides an AI chat advisor with full context of their financial data.

**Live demo:** [Coming soon on Vercel]  
**Demo login:** demo@financeai.com / demo1234

---

## Screenshots

> Dashboard · Transactions · AI Chat · Budgets

---

## Features

| Feature | Tech |
|---|---|
| CSV & PDF statement upload | `pandas`, `pdfplumber`, `BackgroundTasks` |
| Auto-categorisation (ML) | `TF-IDF + Logistic Regression` (scikit-learn) |
| Spending dashboard | `Recharts` (donut, line, bar charts) |
| Anomaly detection | `Isolation Forest` (scikit-learn) |
| AI chat advisor | `Claude` (Anthropic) + RAG pipeline |
| Budget goals & tracking | Real-time progress bars vs. monthly limits |
| JWT authentication | `python-jose`, `bcrypt` |

---

## Tech Stack

**Backend:** FastAPI · PostgreSQL · SQLAlchemy · Alembic  
**AI/ML:** scikit-learn · Anthropic Claude · RAG  
**Frontend:** React 18 · TypeScript · Vite · Tailwind CSS · Recharts  
**DevOps:** Docker · Docker Compose · Railway · Vercel

---

## Quick Start (3 commands)

```bash
# 1. Clone
git clone https://github.com/natanimeva1122/finance-advisor.git
cd finance-advisor

# 2. Add your Anthropic API key
echo "ANTHROPIC_API_KEY=sk-ant-your-key-here" > .env

# 3. Start everything
docker compose up
```

Visit http://localhost:5173

---

## Local Development (without Docker)

### Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy and edit environment file
cp .env.example .env
# Edit .env: add your DATABASE_URL and ANTHROPIC_API_KEY

# Run database migrations
alembic upgrade head

# Start API server
uvicorn app.main:app --reload
# API available at http://localhost:8000
# Swagger docs at http://localhost:8000/docs
```

### Frontend

```bash
cd frontend

npm install

# Set backend URL
echo "VITE_API_URL=http://localhost:8000" > .env

npm run dev
# App available at http://localhost:5173
```

### Run tests

```bash
cd backend
pytest tests/ -v
```

---

## Project Structure

```
finance-advisor/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app entry point
│   │   ├── config.py            # Environment variables
│   │   ├── database.py          # SQLAlchemy engine + session
│   │   ├── models/              # User, Transaction, Budget, ChatMessage
│   │   ├── routers/             # auth, upload, transactions, analytics, budgets, chat
│   │   └── services/
│   │       ├── parser.py        # CSV/PDF → list of dicts
│   │       ├── categoriser.py   # TF-IDF + Logistic Regression
│   │       ├── anomaly.py       # Isolation Forest scorer
│   │       └── rag.py           # RAG pipeline for AI chat
│   ├── tests/
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── pages/               # Dashboard, Upload, Transactions, Budgets, Chat, Auth
│   │   ├── hooks/               # React Query data hooks
│   │   ├── api/                 # Axios client with JWT interceptor
│   │   └── types/               # TypeScript interfaces
│   └── Dockerfile
└── docker-compose.yml
```

---

## API Reference

Full interactive docs available at `/docs` when the backend is running.

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register` | Create account, returns JWT |
| POST | `/auth/login` | Login, returns JWT |
| GET | `/auth/me` | Current user profile |
| POST | `/upload/csv` | Upload CSV bank statement |
| POST | `/upload/pdf` | Upload PDF bank statement |
| GET | `/upload/status/{job_id}` | Poll background job progress |
| GET | `/transactions/` | List transactions (filterable) |
| PUT | `/transactions/{id}` | Correct ML category |
| GET | `/analytics/summary` | Monthly income/expenses/net |
| GET | `/analytics/by-category` | Spend per category |
| GET | `/analytics/monthly-trend` | N-month trend |
| POST | `/chat/message` | AI advisor (RAG) |
| GET | `/chat/history` | Conversation history |

---

## Deployment

### Backend → Railway

1. Go to [railway.app](https://railway.app) → New Project → Deploy from GitHub
2. Select this repo → point to `/backend`
3. Add PostgreSQL plugin (auto-injects `DATABASE_URL`)
4. Set environment variables: `ANTHROPIC_API_KEY`, `SECRET_KEY`

### Frontend → Vercel

1. Go to [vercel.com](https://vercel.com) → New Project → Import from GitHub
2. Set Root Directory to `/frontend`
3. Add environment variable: `VITE_API_URL=https://your-backend.up.railway.app`
4. Deploy

---

## Author

**Natanim Sisay** — CS Student, Hawassa University  
GitHub: [@natanimeva1122](https://github.com/natanimeva1122)
