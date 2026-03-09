from fastapi import FastAPI
from app.routes.api_chat import router as api_chat_router
from app.routes.web import router as web_router
from app.middleware import RateLimitMiddleware

app = FastAPI()

app.add_middleware(RateLimitMiddleware)

app.include_router(api_chat_router)
app.include_router(web_router)
