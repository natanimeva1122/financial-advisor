from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.routers import auth, upload, transactions, analytics, budgets, chat

# Import all models so SQLAlchemy can create their tables
from app.models import user, transaction, budget  # noqa: F401

app = FastAPI(
    title="Finance AI Advisor API",
    description="Personal finance app with ML categorisation, anomaly detection, and RAG chat.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "https://*.vercel.app"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create all tables on startup (use Alembic migrations in production)
Base.metadata.create_all(bind=engine)

app.include_router(auth.router)
app.include_router(upload.router)
app.include_router(transactions.router)
app.include_router(analytics.router)
app.include_router(budgets.router)
app.include_router(chat.router)


@app.get("/")
def root():
    return {"message": "Finance AI Advisor API is running", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}
