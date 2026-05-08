from fastapi import APIRouter

from app.api.v1 import jobs, profiles, recommend, users

api_router = APIRouter(prefix="/api")

api_router.include_router(users.router)
api_router.include_router(profiles.router)
api_router.include_router(jobs.router)
api_router.include_router(recommend.router)
