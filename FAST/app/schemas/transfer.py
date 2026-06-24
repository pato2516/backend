from pydantic import BaseModel, Field, EmailStr
from typing import Optional
from datetime import datetime
from decimal import Decimal
from app.models.transfers import TransferStatus

# 1. Base Schema: Contains fields common to both Create and Read
class TransferBase(BaseModel):
    amount: Decimal = Field(
        ..., 
        gt=0, 
        decimal_places=2, 
        description="The monetary amount must be greater than zero, max 2 decimal places"
    )


class TransferCreate(BaseModel):
    amount: float = Field(..., gt=0, description="The transfer amount must be greater than 0")

class TransferRead(BaseModel):
    id: int
    amount: Decimal
    status: str
    user_id: str

    class Config:
        from_attributes = True  # This allows SQLAlchemy objects to be read

# 3. User Summary: Used to show human-readable info in the Admin table
class UserSummary(BaseModel):
    id: str
    email: EmailStr
    full_name: Optional[str] = None

    class Config:
        from_attributes = True

# 4. Read Schema: The full structure sent to the Frontend
class TransferRead(TransferBase):
    id: int
    user_id: int
    status: TransferStatus
    created_at: datetime
    # We include the related user object to display names/emails in the table
    #user: Optional[UserSummary] = None
    #UserResponse
    class Config:
        from_attributes = True
        use_enum_values = True  # Ensures status returns "Pending" instead of an Enum object

# 5. Admin Action Schema: Used for approving/rejecting
class TransferStatusUpdate(BaseModel):
    status: TransferStatus
    admin_note: Optional[str] = Field(None, max_length=255)

    class Config:
        description = "Schema for admins to change transfer state"