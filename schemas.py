from datetime import datetime
from pydantic import BaseModel, Field
class TransactionCreate(BaseModel):
    card_number: str = Field(..., min_length=15, max_length=16, pattern=r"^\d+$")
    amount: float = Field(..., gt=0)
    merchant: str = Field(..., min_length=1, max_length=100)
    location: str = Field(..., min_length=2, max_length=100)
class TransactionResponse(BaseModel):
    id: int
    card_number: str
    amount: float
    merchant: str
    location: str
    timestamp: datetime
    is_fraud: bool
    risk_score: float
    class Config:
        from_attributes = True