from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field

class RoleType(str, Enum):
    system = "system"
    assistant = "assistant"
    human = "human"

class Message(BaseModel):
    role: RoleType = Field(..., description="Role type")
    content: str

class ChatRequest(BaseModel):
    user_id: int = Field(..., ge=1, le=999999, description="User ID")
    message: str = Field(..., min_length=1, max_length=200)

class ChatResponse(BaseModel):
    user_id: int = Field(..., ge=1, le=999999, description="User ID")
    role: RoleType = Field(..., description="Role type")
    content: str = Field(..., min_length=1)

class ChatRecord(BaseModel):
    user_id: int = Field(..., ge=1, le=999999, description="User ID")
    role: RoleType = Field(..., description="Role type")
    content: str = Field(..., min_length=1, max_length=200)
    timestamp: datetime = Field(..., description="Timestamp")
