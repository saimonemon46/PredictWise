from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

DATABASE_URL = "postgresql://ml_app_user:password123@localhost:5432/ml_app_db"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()








# -- Create the database
# CREATE DATABASE ml_app_db;

# -- Create a user for the app
# CREATE USER ml_app_user WITH PASSWORD 'password123';

# -- Grant privileges
# GRANT ALL PRIVILEGES ON DATABASE ml_app_db TO ml_app_user;
