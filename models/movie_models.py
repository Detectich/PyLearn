from datetime import datetime
from enum import Enum
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class Location(str, Enum):
    MSK = "MSK"
    SPB = "SPB"


class ContractModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Genre(ContractModel):
    name: str = Field(min_length=1)
    id: Optional[int] = None


class ReviewUser(ContractModel):
    fullName: str


class Review(ContractModel):
    userId: UUID
    text: str
    rating: int = Field(ge=0, le=5, strict=True)
    createdAt: datetime
    user: ReviewUser


class Movie(ContractModel):
    id: int = Field(gt=0, strict=True)
    name: str = Field(min_length=1)
    description: str
    genreId: int = Field(gt=0, strict=True)
    imageUrl: Optional[str]
    price: int = Field(ge=1, strict=True)
    rating: float = Field(ge=0, le=5, strict=True)
    location: Location
    published: bool = Field(strict=True)
    createdAt: datetime
    genre: Genre


class MoviesPage(ContractModel):
    movies: list[Movie]
    count: int = Field(ge=0, strict=True)
    page: int = Field(ge=1, strict=True)
    pageSize: int = Field(ge=1, le=20, strict=True)
    pageCount: int = Field(ge=0, strict=True)


class MovieDetails(Movie):
    reviews: list[Review]


class CreateMovieRequest(BaseModel):
    name: str = Field(min_length=3, max_length=100)
    imageUrl: str
    price: int = Field(ge=1)
    description: str = Field(min_length=3)
    location: Location
    published: bool = True
    genreId: int = Field(gt=0)
