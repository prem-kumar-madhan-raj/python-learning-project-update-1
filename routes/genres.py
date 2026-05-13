import crud
from fastapi import APIRouter, status, Depends
from models import Genre, GenreResponse
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from database import get_db

router = APIRouter(prefix="/genres", tags=["genres"])

@router.get("/", response_model=List[GenreResponse], status_code=status.HTTP_200_OK)
async def get_genres(db: AsyncSession = Depends(get_db)):
    return await crud.get_genres(db)

@router.post("/", response_model=GenreResponse, status_code=status.HTTP_201_CREATED)
async def create_genre(genre: Genre, db: AsyncSession = Depends(get_db)):
    return await crud.add_genre(genre, db)