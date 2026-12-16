import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError("Db is not found")

# to communicate
engine = create_engine(DATABASE_URL)

# to create session for trasaction
session = sessionmaker(bind=engine, autoflush=False, autocommit=False)

# for ORM model class
Base = declarative_base()


# connection:
def getDb():
    db = session()
    try:
        yield db
    finally:
        db.close()
