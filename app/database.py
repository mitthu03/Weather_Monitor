#Database engine + session management.

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.config import settings
# FastAPI + Celery worker both with the same file DB.
connect_args = (
    {"check_same_thread": False}
    if settings.DATABASE_URL.startswith("sqlite")
    else {}
)

engine = create_engine(settings.DATABASE_URL, connect_args=connect_args)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    
    # db session 
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    # creating all tables
   
    from app.models import city, weather

    Base.metadata.create_all(bind=engine)