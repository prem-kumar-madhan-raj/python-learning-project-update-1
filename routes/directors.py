import crud
from fastapi import APIRouter, status, Depends
from models import Director, DirectorResponse
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from database import get_db

router = APIRouter(prefix="/directors", tags=["directors"])

@router.get("/", response_model=List[DirectorResponse], status_code=status.HTTP_200_OK)
async def get_directors(db: AsyncSession = Depends(get_db)):
    return await crud.get_directors(db)

@router.post("/", response_model=DirectorResponse, status_code=status.HTTP_201_CREATED)
async def create_director(director: Director, db: AsyncSession = Depends(get_db)):
    return await crud.add_director(director, db)