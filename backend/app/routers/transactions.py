from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.models.transaction import Transaction
from app.models.user import User
from app.routers.auth import get_current_user

router = APIRouter(prefix="/transactions", tags=["transactions"])


class CategoryUpdate(BaseModel):
    category: str


@router.get("/")
def list_transactions(
    month: str | None = Query(None, description="Format: YYYY-MM"),
    category: str | None = Query(None),
    anomaly: bool | None = Query(None),
    limit: int = Query(50, le=200),
    offset: int = Query(0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(Transaction).filter(Transaction.user_id == current_user.id)

    if month:
        year, mon = month.split("-")
        q = q.filter(
            Transaction.date >= f"{year}-{mon}-01",
            Transaction.date < f"{year}-{int(mon)+1:02d}-01" if int(mon) < 12
            else f"{int(year)+1}-01-01",
        )
    if category:
        q = q.filter(Transaction.category == category)
    if anomaly is not None:
        q = q.filter(Transaction.is_anomaly == anomaly)

    total = q.count()
    transactions = q.order_by(Transaction.date.desc()).offset(offset).limit(limit).all()

    return {
        "total": total,
        "items": [
            {
                "id": t.id,
                "date": str(t.date),
                "description": t.description,
                "amount": t.amount,
                "currency": t.currency,
                "category": t.category,
                "category_source": t.category_source,
                "is_anomaly": t.is_anomaly,
                "anomaly_score": t.anomaly_score,
            }
            for t in transactions
        ],
    }


@router.get("/anomalies")
def list_anomalies(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    txns = (
        db.query(Transaction)
        .filter(Transaction.user_id == current_user.id, Transaction.is_anomaly == True)
        .order_by(Transaction.anomaly_score.asc())
        .all()
    )
    return [
        {
            "id": t.id,
            "date": str(t.date),
            "description": t.description,
            "amount": t.amount,
            "category": t.category,
            "anomaly_score": t.anomaly_score,
        }
        for t in txns
    ]


@router.get("/{txn_id}")
def get_transaction(
    txn_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    t = db.query(Transaction).filter(
        Transaction.id == txn_id, Transaction.user_id == current_user.id
    ).first()
    if not t:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return t


@router.put("/{txn_id}")
def update_category(
    txn_id: str,
    body: CategoryUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Allow user to correct the ML-predicted category."""
    t = db.query(Transaction).filter(
        Transaction.id == txn_id, Transaction.user_id == current_user.id
    ).first()
    if not t:
        raise HTTPException(status_code=404, detail="Transaction not found")
    t.category = body.category
    t.category_source = "user"
    db.commit()
    return {"id": t.id, "category": t.category, "category_source": t.category_source}
