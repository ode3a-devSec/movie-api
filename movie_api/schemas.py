from datetime import datetime, timezone
import enum
from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator
from typing import Optional
from enum import Enum


class GenreEnum(str, enum.Enum):
    ACTION = "Action"
    ADVENTURE = "Adventure"
    ANIMATION = "Animation"
    COMEDY = "Comedy"
    CRIME = "Crime"
    DOCUMENTARY = "Documentary"
    DRAMA = "Drama"
    FAMILY = "Family"
    FANTASY = "Fantasy"
    HISTORY = "History"
    HORROR = "Horror"
    MUSIC = "Music"
    MYSTERY = "Mystery"
    ROMANCE = "Romance"
    SCI_FI = "Sci-Fi"
    TV_MOVIE = "TV Movie"
    THRILLER = "Thriller"
    WAR = "War"
    WESTERN = "Western"


class MovieBase(BaseModel):
    title: str
    description: str
    genre: GenreEnum
    release_year: int
    rating: float = Field(gt=0, le=10)
    image_url: HttpUrl

    model_config = ConfigDict(from_attributes=True)

    @field_validator("release_year")
    def validate_year(cls, v: int) -> int:
        current_year = datetime.now(timezone.utc).year
        if v < 1888 or v > current_year:
            raise ValueError(f"release_year must be between 1888 and {current_year}")
        return v


class MovieCreate(MovieBase):
    """Used for POST requests when creating a movie"""

    pass


class MovieUpdate(BaseModel):
    """Used for PUT/PATCH requests. All fields optional for partial updates"""

    title: Optional[str]
    description: Optional[str]
    genre: Optional[GenreEnum]
    release_year: Optional[int]
    rating: Optional[float] = Field(None, gt=0, le=10)
    image_url: Optional[HttpUrl]

    model_config = ConfigDict(from_attributes=True)

    @field_validator("release_year")
    def validate_year(cls, v: int) -> int:
        current_year = datetime.now(timezone.utc).year
        if v < 1888 or v > current_year:
            raise ValueError(f"release_year must be between 1888 and {current_year}")
        return v


class MovieResponse(MovieBase):
    """Response schema including ID and created_at"""

    id: int
    created_at: datetime
