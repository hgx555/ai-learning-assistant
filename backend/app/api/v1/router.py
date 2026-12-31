from fastapi import APIRouter

from app.api.v1.endpoints import health

api_router = APIRouter()
api_router.include_router(health.router, tags=["system"])

# Auth、courses、recordings、notes、quizzes、attempts 和 reports 将在
# API 契约选定后按 docs/api/contract-options.md 接入。
