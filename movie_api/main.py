from datetime import datetime, timezone
import os
import shutil
from typing import List, Optional
from fastapi import FastAPI, Depends, Form, UploadFile, File, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from database import SessionLocal, engine, Base
import crud, schemas, models
from utils import UPLOAD_DIR, save_image, get_image_url

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/movies/", response_model=schemas.MovieResponse)
async def create_movie(
    request: Request,
    title: str = Form(...),
    description: str = Form(...),
    genre: models.GenreEnum = Form(...),
    release_year: int = Form(...),
    rating: float = Form(...),
    image: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    if not (0 < rating <= 10):
        raise HTTPException(status_code=400, detail="Rating must be between 0 and 10")

    # Save poster image
    ts = int(datetime.now(timezone.utc).timestamp())
    filename = f"{ts}_{image.filename}"
    filepath = os.path.join(UPLOAD_DIR, filename)
    try:
        with open(filepath, "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)
    finally:
        image.file.close()

    # Build absolute URL
    image_url = f"{request.base_url}static/uploads/{filename}"

    movie = models.Movie(
        title=title,
        description=description,
        genre=genre.value,
        release_year=release_year,
        rating=rating,
        image_url=image_url,
    )
    db.add(movie)
    db.commit()
    db.refresh(movie)
    return movie


# --- READ ALL ---
@app.get("/movies/", response_model=List[schemas.MovieResponse])
async def get_movies(db: Session = Depends(get_db)):
    movies = db.query(models.Movie).all()
    if not movies:
        raise HTTPException(status_code=404, detail="No movies found")  # type: ignore
    return movies


# --- READ BY ID ---
@app.get("/movies/{movie_id}", response_model=schemas.MovieResponse)
async def get_movie(movie_id: int, db: Session = Depends(get_db)):
    movie = db.query(models.Movie).filter(models.Movie.id == movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")  # type: ignore
    return movie


# --- UPDATE ---
@app.put("/movies/{movie_id}", response_model=schemas.MovieResponse)
async def update_movie(
    request: Request,
    movie_id: int,
    movie_data: schemas.MovieUpdate,
    image: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
):
    movie = db.query(models.Movie).filter(models.Movie.id == movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    if image:
        ts = int(datetime.now(timezone.utc).timestamp())
        filename = f"{ts}_{image.filename}"
        filepath = os.path.join(UPLOAD_DIR, filename)
        try:
            with open(filepath, "wb") as buffer:
                shutil.copyfileobj(image.file, buffer)
        finally:
            image.file.close()
        movie.image_url = f"{request.base_url}static/uploads/{filename}"

    update_data = movie_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(movie, key, value)

    db.commit()
    db.refresh(movie)
    return movie


# --- DELETE ---
@app.delete("/movies/{movie_id}", response_model=dict)
async def delete_movie(movie_id: int, db: Session = Depends(get_db)):
    movie = db.query(models.Movie).filter(models.Movie.id == movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")  # type: ignore

    # Optionally remove poster image from disk
    if os.path.exists(movie.image_url.lstrip("/")):
        os.remove(movie.image_url.lstrip("/"))

    db.delete(movie)
    db.commit()
    return {"detail": f"Movie with id {movie_id} deleted successfully."}
