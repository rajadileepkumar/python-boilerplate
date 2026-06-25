from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.db.base import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate, UserOut
from app.schemas.common import ApiResponse, PaginatedResponse, PaginationParams
from app.core.security import hash_password

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("", response_model=PaginatedResponse[UserOut])
async def list_users(
    params: PaginationParams = Depends(),
    db: AsyncSession = Depends(get_db)
):
    offset = (params.page - 1) * params.page_size
    query = select(User)
    if params.search:
        query = query.where(User.name.ilike(f"%{params.search}%"))
    total = await db.scalar(select(func.count()).select_from(query.subquery()))
    result = await db.execute(query.offset(offset).limit(params.page_size))
    items = result.scalars().all()
    return PaginatedResponse(
        items=items, total=total or 0, page=params.page,
        page_size=params.page_size, total_pages=((total or 0) + params.page_size - 1) // params.page_size
    )

@router.post("", response_model=ApiResponse[UserOut], status_code=status.HTTP_201_CREATED)
async def create_user(payload: UserCreate, db: AsyncSession = Depends(get_db)):
    exists = await db.scalar(select(User).where(User.email == payload.email))
    if exists:
        raise HTTPException(status_code=409, detail="Email already registered")
    user = User(email=payload.email, name=payload.name, hashed_password=hash_password(payload.password))
    db.add(user)
    await db.flush()
    await db.refresh(user)
    return ApiResponse(data=user, message="User created successfully")

@router.get("/{user_id}", response_model=ApiResponse[UserOut])
async def get_user(user_id: str, db: AsyncSession = Depends(get_db)):
    user = await db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return ApiResponse(data=user)

@router.patch("/{user_id}", response_model=ApiResponse[UserOut])
async def update_user(user_id: str, payload: UserUpdate, db: AsyncSession = Depends(get_db)):
    user = await db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(user, field, value)
    return ApiResponse(data=user)

@router.delete("/{user_id}", response_model=ApiResponse[dict])
async def delete_user(user_id: str, db: AsyncSession = Depends(get_db)):
    user = await db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    await db.delete(user)
    return ApiResponse(data={"deleted": True})
