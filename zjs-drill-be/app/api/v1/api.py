# app/api/v1/api.py
from fastapi import APIRouter
from app.api.v1.endpoints import login, roles, ws ,cases,tasks,public,students,games,comments,likes,scores

api_router = APIRouter()
api_router.include_router(login.router, tags=["Login"])
api_router.include_router(roles.router, prefix="/roles", tags=["Roles"])
api_router.include_router(ws.router, prefix="/drill", tags=["Drill-WebSocket"])
api_router.include_router(cases.router, prefix="/cases", tags=["Cases"])
api_router.include_router(tasks.router, prefix="/tasks", tags=["Tasks"])
api_router.include_router(students.router, prefix="/students", tags=["Students"])
api_router.include_router(games.router, prefix="/games", tags=["Games"])
api_router.include_router(comments.router, prefix="/comments", tags=["Comments"])
api_router.include_router(likes.router, prefix="/likes", tags=["Likes"])
api_router.include_router(scores.router, prefix="/scores", tags=["Scores"])

# 新增公开接口模块
api_router.include_router(public.router, prefix="/public") # 新的公开接口模块