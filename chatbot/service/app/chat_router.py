from typing import List

from fastapi import APIRouter, Query, HTTPException
from .models import ChatRequest, ChatResponse
from .chat_service import ChatService

router = APIRouter()

@router.get("/history", response_model=List[ChatResponse])
async def get_chat_history(
        user_id: int = Query(..., ge=1, le=999999, description="User ID")):
    if user_id is None:
        return None
    return ChatService.get_history(user_id=user_id)

@router.post("/chat", response_model=ChatResponse)
async def create_chat(request: ChatRequest):
    if request is None or request.user_id is None or request.message is None:
        raise HTTPException(status_code=404, detail="params not found")
    result = await ChatService.chat(user_id=request.user_id, message=request.message)
    return result