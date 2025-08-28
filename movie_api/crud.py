from sqlalchemy.orm import Session
from models import Movie
from schemas import MovieCreate, MovieUpdate


def get_movies(db: Session):
    return db.query(Movie).all()


def get_movie(db: Session, movie_id: int):
    return db.query(Movie).filter(Movie.id == movie_id).first()


def create_movie(db: Session, movie: MovieCreate, image_url: str):
    db_movie = Movie(
        title=movie.title,
        description=movie.description,
        genre=movie.genre,
        image_url=image_url,
    )
    db.add(db_movie)
    db.commit()
    db.refresh(db_movie)
    return db_movie


def update_movie(db: Session, movie_id: int, movie: MovieUpdate, image_url: str = None):  # type: ignore
    db_movie = get_movie(db, movie_id)
    if db_movie:
        db_movie.title = movie.title  # type: ignore
        db_movie.description = movie.description  # type: ignore
        db_movie.genre = movie.genre  # type: ignore
        if image_url:
            db_movie.image_url = image_url
        db.commit()
        db.refresh(db_movie)
    return db_movie


def delete_movie(db: Session, movie_id: int):
    db_movie = get_movie(db, movie_id)
    if db_movie:
        db.delete(db_movie)
        db.commit()
    return db_movie
