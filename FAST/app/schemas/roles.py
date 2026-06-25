from datetime import datetime
from enum import Enum
from typing import List, Optional
from fastapi import FastAPI, Depends, HTTPException, status
from pydantic import BaseModel, Field


# --- Schema for strict payload validation ---
class RoleUpdateSchema(BaseModel):
    role: str = Field(..., description="Target platform role modifier. Must be 'admin' or 'member'")