import uuid
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.transaction import Transaction
from app.routers.auth import get_current_user
from app.services.parser import parse_csv, parse_pdf
from app.services.categoriser import predict_batch
from app.services.anomaly import score_anomalies

router = APIRouter(prefix="/upload", tags=["upload"])

# In-memory job store (replace with Redis in production)
_jobs: dict[str, dict] = {}


def process_transactions(
    job_id: str,
    raw_rows: list[dict],
    user_id: str,
    db_session_factory,
):
    """Background task: categorise, score anomalies, save to DB."""
    _jobs[job_id] = {"status": "processing", "processed": 0, "total": len(raw_rows)}
    db = db_session_factory()
    try:
        descriptions = [r.get("description", "") for r in raw_rows]
        categories = predict_batch(descriptions)

        scored = score_anomalies(raw_rows)

        for i, (row, cat) in enumerate(zip(scored, categories)):
            txn = Transaction(
                user_id=user_id,
                date=row["date"],
                description=row.get("description", ""),
                amount=row["amount"],
                category=cat,
                category_source="ml",
                is_anomaly=row.get("is_anomaly", False),
                anomaly_score=row.get("anomaly_score"),
            )
            db.add(txn)
            _jobs[job_id]["processed"] = i + 1

        db.commit()
        _jobs[job_id]["status"] = "complete"
    except Exception as e:
        _jobs[job_id]["status"] = "error"
        _jobs[job_id]["error"] = str(e)
        db.rollback()
    finally:
        db.close()


@router.post("/csv")
async def upload_csv(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="File must be a .csv")
    content = await file.read()
    try:
        rows = parse_csv(content)
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"CSV parse error: {e}")

    job_id = str(uuid.uuid4())
    from app.database import SessionLocal
    background_tasks.add_task(process_transactions, job_id, rows, current_user.id, SessionLocal)
    return {"job_id": job_id, "rows_found": len(rows), "status": "queued"}


@router.post("/pdf")
async def upload_pdf(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="File must be a .pdf")
    content = await file.read()
    try:
        rows = parse_pdf(content)
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"PDF parse error: {e}")

    if not rows:
        raise HTTPException(status_code=422, detail="No transaction tables found in PDF")

    job_id = str(uuid.uuid4())
    from app.database import SessionLocal
    background_tasks.add_task(process_transactions, job_id, rows, current_user.id, SessionLocal)
    return {"job_id": job_id, "rows_found": len(rows), "status": "queued"}


@router.get("/status/{job_id}")
def job_status(job_id: str, current_user: User = Depends(get_current_user)):
    job = _jobs.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job
