from sqlmodel import SQLModel, create_engine, Session
from sqlalchemy.orm import sessionmaker, declarative_base, Session

# Corrected URL with @ separating password and host
DATABASE_URL = "postgresql+psycopg2://postgres:AUNTY420@localhost:5432/predictwise"

engine = create_engine(DATABASE_URL, echo=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def init_db():
    from app.models import User
    SQLModel.metadata.create_all(engine)  # creates tables automatically


def get_db():
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()