"""Учебные lax-модели. Контракты живого API находятся в models/movie_models.py."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from models.movie_models import Location


class Genre(BaseModel):
    name: str
    id: Optional[int] = None


class ReviewUser(BaseModel):
    fullName: str


class Review(BaseModel):
    userId: str
    text: str
    rating: int = Field(ge=0, le=5)
    createdAt: datetime
    user: ReviewUser


class Movie(BaseModel):
    id: int = Field(strict=True)
    name: str
    description: str
    genreId: int
    imageUrl: str
    price: int
    rating: float = Field(ge=0, le=5)
    location: Location
    published: bool
    createdAt: datetime
    genre: Genre


class MoviesPage(BaseModel):
    movies: list[Movie]
    count: int
    page: int
    pageSize: int
    pageCount: int


class MovieDetails(Movie):
    reviews: list[Review]
