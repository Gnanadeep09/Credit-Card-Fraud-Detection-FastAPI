from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
import uvicorn
from database import engine, Base, get_db
from models import TransactionModel
from schemas import TransactionCreate, TransactionResponse
app = FastAPI(title="Credit Card Fraud Detection System")
@app.on_event("startup")
async def startup_event():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
@app.post("/transactions/", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
async def process_transaction(transaction: TransactionCreate, db: AsyncSession = Depends(get_db)):
    risk_score = 0.0
    if transaction.amount > 10000.0:
        risk_score += 0.6
    query = select(TransactionModel).where(
        TransactionModel.card_number == transaction.card_number
    ).order_by(TransactionModel.timestamp.desc()).limit(3)
    result = await db.execute(query)
    recent_transactions = result.scalars().all()
    if len(recent_transactions) >= 2:
        time_deltas = []
        for t in recent_transactions:
            time_deltas.append(t.amount)
        if transaction.amount > (sum(time_deltas) / len(time_deltas)) * 3:
            risk_score += 0.3
    is_fraud = risk_score >= 0.7
    db_transaction = TransactionModel(
        card_number=transaction.card_number,
        amount=transaction.amount,
        merchant=transaction.merchant,
        location=transaction.location,
        risk_score=round(min(risk_score, 1.0), 2),
        is_fraud=is_fraud
    )
    db.add(db_transaction)
    await db.commit()
    await db.refresh(db_transaction)
    return db_transaction
@app.get("/transactions/fraud/", response_model=List[TransactionResponse])
async def get_fraudulent_transactions(db: AsyncSession = Depends(get_db)):
    query = select(TransactionModel).where(TransactionModel.is_fraud == True)
    result = await db.execute(query)
    return result.scalars().all()
@app.get("/transactions/card/{card_number}", response_model=List[TransactionResponse])
async def get_card_history(card_number: str, db: AsyncSession = Depends(get_db)):
    query = select(TransactionModel).where(TransactionModel.card_number == card_number)
    result = await db.execute(query)
    return result.scalars().all()
if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)