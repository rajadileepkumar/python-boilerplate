from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate
from app.schemas.common import PaginationParams
from app.core.security import hash_password
from fastapi import HTTPException


class UserService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list(self, params: PaginationParams) -> tuple[list[User], int]:
        offset = (params.page - 1) * params.page_size
        query = select(User)
        if params.search:
            query = query.where(User.name.ilike(f"%{params.search}%"))
        if params.sort_by:
            col = getattr(User, params.sort_by, None)
            if col is not None:
                query = query.order_by(col.desc() if params.sort_order == "desc" else col.asc())
        total = await self.db.scalar(select(func.count()).select_from(query.subquery())) or 0
        result = await self.db.execute(query.offset(offset).limit(params.page_size))
        return result.scalars().all(), total

    async def get_by_id(self, user_id: str) -> User:
        user = await self.db.get(User, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return user

    async def get_by_email(self, email: str) -> User | None:
        return await self.db.scalar(select(User).where(User.email == email))

    async def create(self, payload: UserCreate) -> User:
        if await self.get_by_email(payload.email):
            raise HTTPException(status_code=409, detail="Email already registered")
        user = User(
            email=payload.email,
            name=payload.name,
            hashed_password=hash_password(payload.password)
        )
        self.db.add(user)
        await self.db.flush()
        await self.db.refresh(user)
        return user

    async def update(self, user_id: str, payload: UserUpdate) -> User:
        user = await self.get_by_id(user_id)
        for field, value in payload.model_dump(exclude_none=True).items():
            setattr(user, field, value)
        await self.db.flush()
        return user

    async def delete(self, user_id: str) -> None:
        user = await self.get_by_id(user_id)
        await self.db.delete(user)
