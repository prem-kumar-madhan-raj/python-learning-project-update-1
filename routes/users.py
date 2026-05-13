from fastapi import APIRouter, status, Depends
from models import UserResponse, UserCreate
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
import crud

router = APIRouter(prefix="/users", tags=["users"])

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register_user(user: UserCreate, db: AsyncSession = Depends(get_db)):
    return await crud.create_user(user, db)

@router.post("/login", response_model=UserResponse, status_code=status.HTTP_200_OK)
async def login_user(userLogin: UserCreate, db: AsyncSession = Depends(get_db)):
    return await crud.login_user(userLogin.email, userLogin.password, db)