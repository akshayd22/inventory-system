import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Load .env if present
load_dotenv()

# PostgreSQL connection string
# format: postgresql://username:password@host:port/database_name
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/postgres",
)

# The engine is the actual connection to the database
engine = create_engine(DATABASE_URL)

# SessionLocal is a factory - every request gets its own session
sessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base is the parent class for all the models will inherit from
Base = declarative_base()

# This is dependancy - FastAPI will call this for every request

def get_db():
    db = sessionLocal()
    try: 
        yield db        # give the session to the route
    finally:
        db.close()      # always close the session

# dependency
# fastapi will call this for every request
# it will get the session from the database and yield it to the route
# it will then close the session after the route is finished
# this is a good way to ensure that the session is closed and the database is not left open
# this is a good way to ensure that the session is closed and the database is not left open