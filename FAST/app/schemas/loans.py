from datetime import datetime
from enum import Enum
from typing import List, Optional
from fastapi import FastAPI, Depends, HTTPException, status
from pydantic import BaseModel, Field
# --- Enums matching your status column ---

class LoanStatus(str, Enum):
    APPROVED = "Approved"
    REJECTED = "Rejected"
    CLARIFICATION = "Pending Clarification"

# --- Supported Loan Types Enum ---
class LoanType(str, Enum):
    PERSONAL = "Personal"
    BUSINESS = "Business"
    EMERGENCY = "Emergency"
# --- Request Schemas (Pydantic v2) ---

class BaseDecisionRequest(BaseModel):
    notes: Optional[str] = Field(None, description="Internal review notes to attach or log")

class ApproveRequest(BaseDecisionRequest):
    counter_amount: Optional[float] = Field(None, gt=0, description="Optional adjusted approved amount if different from original request")

class RejectRequest(BaseDecisionRequest):
    rejection_reason: str = Field(..., description="The definitive reason for declining the loan")

class ClarificationRequest(BaseDecisionRequest):
    required_documents: List[str] = Field(..., description="List of items or documents required from the user")


# --- Response Schema ---

class LoanResponse(BaseModel):
    id: int
    user_id: int
    amount: float
    status: str
    loan_type: str
    created_at: datetime

    class Config:
        # Allows Pydantic to read data directly from SQLAlchemy ORM objects
        from_attributes = True




# --- Request Schema ---
class LoanApplyRequest(BaseModel):
    amount: float = Field(..., gt=0, description="The principal amount requested for the loan")
    loan_type: LoanType = Field(..., description="The classification/category of the loan")


# --- Response Schema ---
class LoanApplicationResponse(BaseModel):
    id: int
    user_id: int
    amount: float
    status: str
    loan_type: str
    created_at: datetime

    class Config:
        from_attributes = True



# 1. Define the input validation schema
class LoanApplicationCreate(BaseModel):
    amount: float = Field(..., gt=0, description="The principal amount requested")
    term_months: int = Field(..., gt=0, description="Loan duration in months")
    purpose: str = Field(..., min_length=3, description="Reason for applying")
    loan_type: str = Field("Personal", description="Type of loan (e.g., Personal, Business)") # <-- Make sure this line exists!        