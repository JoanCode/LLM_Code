from dns.name import empty
from fastapi import FastAPI, Request, Query
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from typing import List, Optional
import time
import translation_service.app.translation as translation

from translation_service.app.models import TranslationRequest, TranslationResponse, HistoryRequest

app = FastAPI(title="LangChain Translation API")

# 1. CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. 日志中间件
class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        print(f"➡️ 请求 {request.method} {request.url}")
        response = await call_next(request)
        print(f"⬅️ 响应状态 {response.status_code}")
        return response

app.add_middleware(LoggingMiddleware)

# 3. 耗时监控中间件
class TimerMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start = time.time()
        response = await call_next(request)
        duration = time.time() - start
        response.headers["X-Process-Time"] = str(round(duration, 4))
        return response

app.add_middleware(TimerMiddleware)

# 4. 全局异常捕获中间件
class ExceptionMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        try:
            response = await call_next(request)
            return response
        except Exception as e:
            # 记录错误日志
            print(f"❌ 捕获到异常: {str(e)}")
            return JSONResponse(
                status_code=500,
                content={"error": "服务器内部错误", "detail": str(e)},
            )

app.add_middleware(ExceptionMiddleware)

@app.post("/translate", response_model=TranslationResponse)
async def translate(request: TranslationRequest):
    if request.user_id is None or request.target_language is None or request.source_txt is None:
        return JSONResponse(
            status_code=406,
            content={"参数不能为空！"}
        )
    result = await translation.translate(request.user_id, request.source_language, request.target_language, request.source_txt)
    return TranslationResponse(user_id=request.user_id, source_txt=request.source_txt, target_txt=result)

@app.get("/history", response_model=List[TranslationResponse])
async def history(
        user_id: Optional[int] = Query(None, description="User ID"),
        limit: Optional[int] = Query(10, le=100, description="Limit, default 10")
):
    filters = {}
    if user_id is not None:
        filters = {"user_id": user_id}
    print(filters, limit)
    records = translation.get_history(filters=filters, limit=limit)
    return records

