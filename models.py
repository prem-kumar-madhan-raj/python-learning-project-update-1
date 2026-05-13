from pydantic import BaseModel, Field, model_validator, computed_field, ConfigDict
from typing import Optional, List
from enum import Enum

# Director Models

class Director(BaseModel):
    name: str = Field(..., min_length=1, max_length=30)
    country: Optional[str] = None

class DirectorResponse(BaseModel):
    id: int
    name: str
    country: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)

# Genre Models

class Genre(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)

class GenreResponse(BaseModel):
    id: int
    name: str
    model_config = ConfigDict(from_attributes=True)

# Movie Models

class MovieBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    @computed_field
    @property
    def rating_category(self) -> str:
        if not hasattr(self, "rating") or self.rating is None:
            return None
        if self.rating >= 9:
            return "Masterpiece"
        elif self.rating >= 8:
            return "SuperHit"
        elif self.rating >= 7:
            return "Hit"
        else:
            return "Average"
    
    @model_validator(mode="after")
    def validate_rating(self):
        rating = getattr(self, 'rating', None)
        genres = getattr(self, 'genres', None)

        if rating is not None and rating >= 9:
            if not genres:
                raise ValueError("Masterpiece movies must have at least one genre.")
        return self
            
class Movie(MovieBase):
    title: str = Field(..., min_length=1, max_length=100)
    year: int = Field(..., ge=1900, le=2026)
    rating: float = Field(..., ge=0, le=10)
    director_id: Optional[int] = None
    genres: Optional[List[int]] = None

class MovieUpdate(MovieBase):
    title: Optional[str] = Field(None, min_length=1, max_length=100)
    year: Optional[int] = Field(None, ge=1900, le=2026)
    rating: Optional[float] = Field(None, ge=0, le=10)
    director_id: Optional[int] = None
    genre_ids: Optional[List[int]] = None

class MovieResponse(BaseModel):
    id: int
    title: str
    year: int
    rating: float
    director: Optional[DirectorResponse] = None
    genres: Optional[List[GenreResponse]] = None
    model_config = ConfigDict(from_attributes=True)

class SortBy(str,Enum):
    year = "year"
    rating = "rating"


class UserCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=30)
    email: str = Field(..., min_length=1, max_length=50)
    password: str = Field(..., min_length=6, max_length=128)

class UserLogin(BaseModel):
    email: str = Field(..., min_length=1, max_length=50)
    password: str = Field(..., min_length=6, max_length=128)

class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    is_active: bool
    is_admin: bool
    model_config = ConfigDict(from_attributes=True)