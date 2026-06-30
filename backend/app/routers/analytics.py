from datetime import date
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models.transaction import Transaction
from app.models.user import User
from app.routers.auth import get_current_user

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/summary")
def summary(
    month: str | None = Query(None, description="YYYY-MM, defaults to current month"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not month:
        today = date.today()
        month = f"{today.year}-{today.month:02d}"

    year, mon = month.split("-")
    start = f"{year}-{mon}-01"
    end = f"{year}-{int(mon)+1:02d}-01" if int(mon) < 12 else f"{int(year)+1}-01-01"

    txns = db.query(Transaction).filter(
        Transaction.user_id == current_user.id,
        Transaction.date >= start,
        Transaction.date < end,
    ).all()

    income = sum(t.amount for t in txns if t.amount > 0)
    expenses = sum(abs(t.amount) for t in txns if t.amount < 0)
    anomaly_count = sum(1 for t in txns if t.is_anomaly)

    return {
        "month": month,
        "total_income": round(income, 2),
        "total_expenses": round(expenses, 2),
        "net": round(income - expenses, 2),
        "transaction_count": len(txns),
        "anomaly_count": anomaly_count,
    }


@router.get("/by-category")
def by_category(
    month: str | None = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not month:
        today = date.today()
        month = f"{today.year}-{today.month:02d}"

    year, mon = month.split("-")
    start = f"{year}-{mon}-01"
    end = f"{year}-{int(mon)+1:02d}-01" if int(mon) < 12 else f"{int(year)+1}-01-01"

    rows = (
        db.query(Transaction.category, func.sum(func.abs(Transaction.amount)))
        .filter(
            Transaction.user_id == current_user.id,
            Transaction.date >= start,
            Transaction.date < end,
            Transaction.amount < 0,
        )
        .group_by(Transaction.category)
        .all()
    )

    return [{"category": cat or "Other", "total": round(total, 2)} for cat, total in rows]


@router.get("/monthly-trend")
def monthly_trend(
    months: int = Query(6, le=24),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    from datetime import timedelta
    today = date.today()
    results = []
    for i in range(months - 1, -1, -1):
        # Go back i months
        m = today.month - i
        y = today.year
        while m <= 0:
            m += 12
            y -= 1
        start = f"{y}-{m:02d}-01"
        end_m = m + 1 if m < 12 else 1
        end_y = y if m < 12 else y + 1
        end = f"{end_y}-{end_m:02d}-01"

        txns = db.query(Transaction).filter(
            Transaction.user_id == current_user.id,
            Transaction.date >= start,
            Transaction.date < end,
        ).all()

        results.append({
            "month": f"{y}-{m:02d}",
            "expenses": round(sum(abs(t.amount) for t in txns if t.amount < 0), 2),
            "income": round(sum(t.amount for t in txns if t.amount > 0), 2),
        })
    return results


@router.get("/top-merchants")
def top_merchants(
    month: str | None = Query(None),
    limit: int = Query(10),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not month:
        today = date.today()
        month = f"{today.year}-{today.month:02d}"

    year, mon = month.split("-")
    start = f"{year}-{mon}-01"
    end = f"{year}-{int(mon)+1:02d}-01" if int(mon) < 12 else f"{int(year)+1}-01-01"

    rows = (
        db.query(Transaction.description, func.sum(func.abs(Transaction.amount)).label("total"), func.count().label("count"))
        .filter(
            Transaction.user_id == current_user.id,
            Transaction.date >= start,
            Transaction.date < end,
            Transaction.amount < 0,
        )
        .group_by(Transaction.description)
        .order_by(func.sum(func.abs(Transaction.amount)).desc())
        .limit(limit)
        .all()
    )

    return [{"merchant": r.description, "total": round(r.total, 2), "count": r.count} for r in rows]
