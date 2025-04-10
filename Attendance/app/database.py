from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
import os

# Get PostgresSQL URL
SQLALCHEMY_DATABASE_URL = "postgresql://postgres:password123@localhost:5432/attendance"

engine = create_engine(SQLALCHEMY_DATABASE_URL, echo=True) # echo for debugging logs

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

# Setting up a declarative base for ORM models:
class Base(DeclarativeBase):
    pass

