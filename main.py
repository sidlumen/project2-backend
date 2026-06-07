from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import Optional

from database import engine, get_db
from models import Movie, Review, Base
from schemas import MovieCreate, MovieUpdate, MovieResponse, ReviewCreate, ReviewResponse

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Movie Watchlist API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def read_root():
    return {"message": "Welcome to Movie Watchlist API"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/movies", response_model=list[MovieResponse])
def get_movies(status: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(Movie)
    if status:
        query = query.filter(Movie.status == status)
    return query.all()


@app.get("/movies/stats")
def get_stats(db: Session = Depends(get_db)):
    movies = db.query(Movie).all()
    total = len(movies)

    status_counts = {"want_to_watch": 0, "watching": 0, "watched": 0}
    for movie in movies:
        if movie.status in status_counts:
            status_counts[movie.status] += 1

    all_reviews = db.query(Review).all()
    average_rating = (
        sum(r.rating for r in all_reviews) / len(all_reviews) if all_reviews else None
    )

    return {"total": total, "by_status": status_counts, "average_rating": average_rating}


@app.get("/movies/{movie_id}", response_model=MovieResponse)
def get_movie(movie_id: int, db: Session = Depends(get_db)):
    movie = db.query(Movie).filter(Movie.id == movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")
    return movie


@app.post("/movies", response_model=MovieResponse, status_code=201)
def create_movie(data: MovieCreate, db: Session = Depends(get_db)):
    movie = Movie(**data.model_dump())
    db.add(movie)
    db.commit()
    db.refresh(movie)
    return movie


@app.put("/movies/{movie_id}", response_model=MovieResponse)
def update_movie(movie_id: int, updates: MovieUpdate, db: Session = Depends(get_db)):
    movie = db.query(Movie).filter(Movie.id == movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")
    for field, value in updates.model_dump(exclude_none=True).items():
        setattr(movie, field, value)
    db.commit()
    db.refresh(movie)
    return movie


@app.delete("/movies/{movie_id}")
def delete_movie(movie_id: int, db: Session = Depends(get_db)):
    movie = db.query(Movie).filter(Movie.id == movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")
    db.delete(movie)
    db.commit()
    return {"message": "Movie deleted"}


@app.get("/movies/{movie_id}/reviews", response_model=list[ReviewResponse])
def get_reviews(movie_id: int, db: Session = Depends(get_db)):
    movie = db.query(Movie).filter(Movie.id == movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")
    return movie.reviews


@app.post("/movies/{movie_id}/reviews", response_model=ReviewResponse, status_code=201)
def add_review(movie_id: int, data: ReviewCreate, db: Session = Depends(get_db)):
    movie = db.query(Movie).filter(Movie.id == movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")
    review = Review(movie_id=movie_id, **data.model_dump())
    db.add(review)
    db.commit()
    db.refresh(review)
    return review
