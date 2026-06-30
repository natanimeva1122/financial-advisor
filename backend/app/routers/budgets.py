from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel
from app.database import get_db
from app.models.budget import Budget
from app.models.transaction import Transaction
from app.models.user import User
from app.routers.auth import get_current_user

router = APIRouter(prefix="/budgets", tags=["budgets"])


class BudgetCreate(BaseModel):
    category: str
    monthly_limit: float
    month: str  # YYYY-MM


class BudgetUpdate(BaseModel):
    monthly_limit: float


@router.get("/")
def list_budgets(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    today = date.today()
    current_month_start = f"{today.year}-{today.month:02d}-01"
    end_m = today.month + 1 if today.month < 12 else 1
    end_y = today.year if today.month < 12 else today.year + 1
    current_month_end = f"{end_y}-{end_m:02d}-01"

    budgets = db.query(Budget).filter(Budget.user_id == current_user.id).all()
    result = []
    for b in budgets:
        spent_row = db.query(func.sum(func.abs(Transaction.amount))).filter(
            Transaction.user_id == current_user.id,
            Transaction.category == b.category,
            Transaction.date >= current_month_start,
            Transaction.date < current_month_end,
            Transaction.amount < 0,
        ).scalar()
        spent = round(float(spent_row or 0), 2)
        result.append({
            "id": b.id,
            "category": b.category,
            "monthly_limit": b.monthly_limit,
            "month": str(b.month),
            "spent": spent,
            "remaining": round(b.monthly_limit - spent, 2),
            "percentage": round((spent / b.monthly_limit) * 100, 1) if b.monthly_limit else 0,
        })
    return result


@router.post("/", status_code=201)
def create_budget(
    body: BudgetCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    year, mon = body.month.split("-")
    month_date = date(int(year), int(mon), 1)
    budget = Budget(
        user_id=current_user.id,
        category=body.category,
        monthly_limit=body.monthly_limit,
        month=month_date,
    )
    db.add(budget)
    db.commit()
    db.refresh(budget)
    return budget


@router.put("/{budget_id}")
def update_budget(
    budget_id: str,
    body: BudgetUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    b = db.query(Budget).filter(Budget.id == budget_id, Budget.user_id == current_user.id).first()
    if not b:
        raise HTTPException(status_code=404, detail="Budget not found")
    b.monthly_limit = body.monthly_limit
    db.commit()
    return {"id": b.id, "monthly_limit": b.monthly_limit}


@router.delete("/{budget_id}", status_code=204)
def delete_budget(
    budget_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    b = db.query(Budget).filter(Budget.id == budget_id, Budget.user_id == current_user.id).first()
    if not b:
        raise HTTPException(status_code=404, detail="Budget not found")
    db.delete(b)
    db.commit()
