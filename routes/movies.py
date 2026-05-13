import crud
from fastapi import APIRouter, status, Depends
from models import Movie, MovieResponse, SortBy, MovieUpdate
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from database import get_db

router = APIRouter(prefix="/movies", tags=["movies"])

@router.get("/", response_model=List[MovieResponse], status_code=status.HTTP_200_OK)
async def get_movies(page: int = 1, size: int = 10, db:AsyncSession = Depends(get_db)):
    return await crud.get_movies(page, size, db)

@router.get("/search", response_model=List[MovieResponse], status_code=status.HTTP_200_OK)
async def search_movies(title: str, db: AsyncSession = Depends(get_db)):
    return await crud.search_movies(title, db)

@router.get("/filter", response_model=List[MovieResponse], status_code=status.HTTP_200_OK)
async def filter_movies(db: AsyncSession = Depends(get_db), year: Optional[int] = None, min_rating: Optional[float] = None):
    return await crud.filter_movies(db, min_rating, year)

@router.get("/sort/{sort_by}", response_model=List[MovieResponse], status_code=status.HTTP_200_OK)
async def sort_movies(sort_by: SortBy, db: AsyncSession = Depends(get_db)):
    return await crud.sort_movies(sort_by, db)

@router.get("/{movie_id}", response_model=Optional[MovieResponse], status_code=status.HTTP_200_OK)
async def get_movie_by_id(movie_id: int, db:AsyncSession = Depends(get_db)):
    return await crud.get_movie_by_id(movie_id, db)

@router.post("/", response_model=MovieResponse, status_code=status.HTTP_201_CREATED)
async def create_movie(movie: Movie, db: AsyncSession = Depends(get_db)):
    return await crud.create_movie(movie, db)

@router.put("/{movie_id}", response_model=MovieResponse, status_code=status.HTTP_200_OK)
async def update_movie(movie_id: int, movie: MovieUpdate, db: AsyncSession = Depends(get_db)):
    return await crud.update_movie(movie_id, movie, db)

@router.delete("/{movie_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_movie(movie_id: int, db: AsyncSession = Depends(get_db)):
    await crud.delete_movie(movie_id, db)
    return None