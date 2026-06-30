"""
RAG (Retrieval-Augmented Generation) chat pipeline.
Retrieves the most relevant transactions for the user's question,
then passes them as context to Claude — grounded answers, no hallucination.
"""
import anthropic
from sqlalchemy.orm import Session
from app.models.transaction import Transaction
from app.config import settings


def retrieve_relevant_transactions(
    question: str,
    user_id: str,
    db: Session,
    k: int = 20,
) -> list[dict]:
    """
    Simple keyword-based retrieval (works without pgvector).
    For production: replace with pgvector cosine similarity search.
    """
    all_txns = (
        db.query(Transaction)
        .filter(Transaction.user_id == user_id)
        .order_by(Transaction.date.desc())
        .limit(100)
        .all()
    )

    # Score by keyword overlap with the question
    q_words = set(question.lower().split())
    scored = []
    for t in all_txns:
        desc_words = set(t.description.lower().split())
        cat_words = set((t.category or "").lower().split())
        overlap = len(q_words & (desc_words | cat_words))
        scored.append((overlap, t))

    scored.sort(key=lambda x: x[0], reverse=True)
    top = [t for _, t in scored[:k]] if scored else all_txns[:k]

    return [
        {
            "date": str(t.date),
            "description": t.description,
            "amount": t.amount,
            "category": t.category or "Uncategorised",
            "is_anomaly": t.is_anomaly,
        }
        for t in top
    ]


def build_context(transactions: list[dict]) -> str:
    """Format transactions as a readable context block for the LLM."""
    lines = ["DATE | DESCRIPTION | AMOUNT | CATEGORY | ANOMALY"]
    for t in transactions:
        flag = "⚠ FLAGGED" if t["is_anomaly"] else ""
        lines.append(
            f"{t['date']} | {t['description']} | ${t['amount']:.2f} | {t['category']} {flag}"
        )
    return "\n".join(lines)


def chat_with_rag(
    question: str,
    user_id: str,
    db: Session,
    history: list[dict] | None = None,
) -> str:
    """
    Run the RAG pipeline:
    1. Retrieve relevant transactions
    2. Build context
    3. Call Claude with context + question
    4. Return the answer
    """
    relevant = retrieve_relevant_transactions(question, user_id, db)
    context = build_context(relevant)

    system_prompt = f"""You are a personal finance advisor AI. 
You have access to the user's real transaction data shown below.
Answer only using this data — never invent transactions that aren't here.
Be specific: reference actual amounts, dates, and merchant names.
Keep answers concise and actionable.

TRANSACTION DATA:
{context}
"""

    client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

    messages = []
    if history:
        for msg in history[-6:]:  # include last 3 turns for context
            messages.append({"role": msg["role"], "content": msg["content"]})
    messages.append({"role": "user", "content": question})

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1000,
        system=system_prompt,
        messages=messages,
    )

    return response.content[0].text
