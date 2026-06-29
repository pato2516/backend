# --- Pydantic Validation Schemas ---
from pydantic import BaseModel


class TransactionCreate(BaseModel):
    user_id: int
    account_type: str
    action: str  # "Deposit" or "Withdraw"
    amount: float

class GroupCreate(BaseModel):
    name: str
    target_amount: float
    members_count: int
    deadline: str