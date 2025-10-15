from enum import Enum
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class Language(str, Enum):
    zh = "中文"
    en = "英文"

    @classmethod
    def label(cls, code: str) -> str:
        try:
            return cls[code.lower()].value
        except KeyError:
            raise ValueError(f"Unsupported language code: {code}")

class TranslationRequest(BaseModel):
    user_id: int = Field(..., ge=1, le=9999999999, description="User ID")
    source_language: Optional[str] = Field(None, description="Source language")
    target_language: str = Field(..., min_length=1, max_length=15, description="Target language")
    source_txt: str = Field(..., min_length=1, max_length=100)

class TranslationResponse(BaseModel):
    user_id: int = Field(..., ge=1, le=9999999999, description="User ID")
    source_txt: str = Field(..., min_length=1, max_length=100)
    target_txt: str

# 存入mongoDB的
class TranslationRecord(BaseModel):
    id: str = Field(..., alias="_id")
    user_id: int = Field(..., ge=1, le=9999999999, description="User ID")
    source_language: str = Field(..., min_length=1, max_length=15)
    target_language: str = Field(..., min_length=1, max_length=15)
    source_txt: str = Field(..., min_length=1, max_length=100)
    target_txt: str
    timestamp: datetime

class HistoryRequest(BaseModel):
    user_id: Optional[int] = Field(None, description="User ID")
    limit: Optional[int] = Field(10, ge=1, le=100)
