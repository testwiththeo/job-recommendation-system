from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import (
    blacklist_token,
    create_access_token,
    hash_password,
    verify_password,
)
from app.models.models import User, UserProfile
from app.schemas.user import UserLoginRequest, UserRegisterRequest


class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def register(self, payload: UserRegisterRequest) -> User:
        result = await self.db.execute(select(User).where(User.email == payload.email))
        if result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already registered.",
            )

        user = User(
            email=payload.email,
            password_hash=hash_password(payload.password),
            role=payload.role,
        )
        self.db.add(user)
        await self.db.flush()

        profile = UserProfile(user_id=user.id)
        self.db.add(profile)
        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def login(self, payload: UserLoginRequest) -> dict:
        result = await self.db.execute(select(User).where(User.email == payload.email))
        user: User | None = result.scalar_one_or_none()

        if not user or not verify_password(payload.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password.",
            )

        token = create_access_token(subject=user.id, role=user.role.value)
        return {
            "access_token": token,
            "token_type": "bearer",
            "user_id": user.id,
            "role": user.role.value,
        }

    async def logout(self, raw_token: str) -> dict:
        blacklist_token(raw_token)
        return {"message": "Successfully logged out."}
