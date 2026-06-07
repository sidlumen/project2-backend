from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ReviewCreate(BaseModel):
    rating: int = Field(..., ge=1, le=10)
    review_text: Optional[str] = None


class ReviewResponse(BaseModel):
    id: int
    movie_id: int
    rating: int
    review_text: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class MovieCreate(BaseModel):
    title: str
    director: Optional[str] = None
    genre: Optional[str] = None
    year: Optional[int] = None
    status: str = "want_to_watch"


class MovieUpdate(BaseModel):
    title: Optional[str] = None
    director: Optional[str] = None
    genre: Optional[str] = None
    year: Optional[int] = None
    status: Optional[str] = None


class MovieResponse(BaseModel):
    id: int
    title: str
    director: Optional[str]
    genre: Optional[str]
    year: Optional[int]
    status: str
    reviews: list[ReviewResponse] = []

    model_config = {"from_attributes": True}
