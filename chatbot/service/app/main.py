# backend/app/main.py
import time

import uvicorn
from fastapi import FastAPI, Request, HTTPException
from .chat_router import router
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
import chatbot.service.app.db as db

app = FastAPI(title="DeepSeek Chatbot")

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


app.include_router(router, prefix="/api")

@app.on_event("startup")
async def startup_event():
    print("应用启动时执行，例如连接数据库")

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse({"detail": str(exc.detail)}, status_code=exc.status_code)

@app.on_event("shutdown")
def shutdown_event():
    db.mongo_close()
    print("MongoDB连接已断开")

if __name__ == "__main__":
    uvicorn.run("chatbot.service.app.main:app", host="0.0.0.0", port=8000, reload=True)