from sqlmodel import SQLModel, create_engine, Session

# Corrected URL with @ separating password and host
DATABASE_URL = "postgresql+psycopg2://postgres:AUNTY420@localhost:5432/predictwise"

engine = create_engine(DATABASE_URL, echo=True)

def init_db():
    from app.models import User
    SQLModel.metadata.create_all(engine)  # creates tables automatically
