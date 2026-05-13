from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy import select
from exceptions import MovieNotFoundException, MovieAlreadyExistsException, UserAlreadyExistsException, InvalidCredentialsException
from models import DirectorResponse, GenreResponse, Movie, MovieUpdate, SortBy, Director, Genre, UserCreate, UserResponse
from db_models import Director as DBDirector, Genre as DBGenre, Movie as DBMovie, User as DBUser
from typing import Optional, List
from auth import hash_password, verify_password


#user operations

async def create_user(user: UserCreate, db: AsyncSession) -> UserResponse:
    result = await db.execute(select(DBUser).where(DBUser.email == user.email))
    existing_user = result.scalars().first()

    if existing_user:
        raise UserAlreadyExistsException(user.email)

    hashed_password = hash_password(user.password)
    new_user = DBUser(name=user.name, email=user.email, hashed_password=hashed_password)
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return new_user

async def get_user_by_email(email: str, db: AsyncSession) -> Optional[UserResponse]:
    result = await db.execute(select(DBUser).where(DBUser.email == email))
    return result.scalars().first()

async def login_user(email: str, password: str, db: AsyncSession) -> UserResponse:
    user = await get_user_by_email(email, db)

    if user and verify_password(password, user.hashed_password):
        return user
    else:
        raise InvalidCredentialsException()

# Director operations

async def get_directors(db: AsyncSession) -> List[DirectorResponse]:
    result = await db.execute(select(DBDirector))
    return result.scalars().all()

async def add_director(director: Director, db: AsyncSession) -> DirectorResponse:
    new_director = DBDirector(name=director.name, country=director.country)
    db.add(new_director)
    await db.commit()
    await db.refresh(new_director)
    return new_director

# Genre operations

async def get_genres(db: AsyncSession) -> List[GenreResponse]:
    result = await db.execute(select(DBGenre))
    return result.scalars().all()

async def add_genre(genre: Genre, db: AsyncSession) -> GenreResponse:
    new_genre = DBGenre(name=genre.name)
    db.add(new_genre)
    await db.commit()
    await db.refresh(new_genre)
    return new_genre

# Movie operations

async def get_movies(page: int, size:int, db: AsyncSession) -> List[Movie]:
    result = await db.execute(select(DBMovie).options(selectinload(DBMovie.director)).options(selectinload(DBMovie.genres)).offset((page - 1) * size).limit(size))
    return result.scalars().all()

async def get_movie_by_id(movie_id: int, db: AsyncSession) -> Optional[Movie]:
    result = await db.execute(select(DBMovie).where(DBMovie.id == movie_id).options(selectinload(DBMovie.director)).options(selectinload(DBMovie.genres)))
    movie = result.scalars().first()

    if movie is None:
        raise MovieNotFoundException(movie_id)
    return movie

async def create_movie(movie: Movie, db: AsyncSession) -> Movie:
    result = await db.execute(select(DBMovie).where(DBMovie.title.ilike(f"%{movie.title}%")))
    existing_movie = result.scalars().first()

    if existing_movie:
        raise MovieAlreadyExistsException(movie.title)
    
    new_movie = DBMovie(
        title=movie.title,
        year=movie.year,
        rating=movie.rating,
        director_id=movie.director_id
    )

    if movie.genres:
        result = await db.execute(select(DBGenre).where(DBGenre.id.in_(movie.genres)))
        genres = result.scalars().all()
        new_movie.genres = genres

    db.add(new_movie)
    await db.commit()
    await db.refresh(new_movie)

    return new_movie

async def update_movie(movie_id: int, movie_update: MovieUpdate, db: AsyncSession) -> Movie:
    movie = await get_movie_by_id(movie_id, db)
    update_fields = movie_update.model_dump(exclude_unset=True)
    genre_ids = update_fields.pop("genre_ids", None)

    for key, value in update_fields.items():
        setattr(movie, key, value)

    if genre_ids is not None:
        result = await db.execute(select(DBGenre).where(DBGenre.id.in_(genre_ids)))
        movie.genres = result.scalars().all()

    await db.commit()
    await db.refresh(movie)
    return movie

async def delete_movie(movie_id: int, db: AsyncSession) -> None:
    movie = await get_movie_by_id(movie_id, db)
    await db.delete(movie)
    await db.commit()
    return None

async def sort_movies(sort_by: SortBy, db: AsyncSession) -> List[Movie]:
    result = await db.execute(select(DBMovie).options(selectinload(DBMovie.director)).options(selectinload(DBMovie.genres)).order_by(getattr(DBMovie, sort_by.value).desc()))
    return result.scalars().all()

async def search_movies(title: str, db: AsyncSession) -> List[Movie]:
    result = await db.execute(select(DBMovie).where(DBMovie.title.ilike(f"%{title}%")).options(selectinload(DBMovie.director)).options(selectinload(DBMovie.genres)))
    return result.scalars().all()

async def filter_movies(db: AsyncSession, min_rating: Optional[float], year: Optional[int]) -> List[Movie]:
    query = select(DBMovie).options(selectinload(DBMovie.director)).options(selectinload(DBMovie.genres))

    if min_rating is not None:
        query = query.where(DBMovie.rating >= min_rating)
    if year is not None:
        query = query.where(DBMovie.year == year)

    result = await db.execute(query)
    return result.scalars().all()