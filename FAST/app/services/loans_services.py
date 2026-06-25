from datetime import datetime
from enum import Enum
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.loans import Loan, LoanStatus
from app.models.user import UserUpdate, User
from app.api.deps import get_current_admin


def verify_admin_role(token_data: dict = Depends(get_current_admin)):
    if token_data.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied. Only administrators can perform this action."
        )
    return token_data