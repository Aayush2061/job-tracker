# Database setup: creates the SQLite engine, the SessionLocal factory
# (used to open sessions), and the Base class that all table models inherit from.

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

from config import settings

url = settings.database_url
if url.startswith("postgres://"):
    url = url.replace("postgres://", "postgresql+psycopg://", 1)
elif url.startswith("postgresql://"):
    url = url.replace("postgresql://", "postgresql+psycopg://", 1)

connect_args = {"check_same_thread": False} if url.startswith("sqlite") else {}

engine = create_engine(url, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


# What each part does
# DATABASE_URL says which database to use. sqlite:///./jobs.db means "a file called jobs.db in this folder". Later we'll swap this one line for PostgreSQL.
# create_engine(...) creates the connection to the database. It's the "phone line" to it.
# check_same_thread: False is a SQLite-only setting. FastAPI handles requests on different threads, and SQLite would complain without it. You won't need this with PostgreSQL.
# SessionLocal is a factory that creates sessions. A session is one conversation with the database: you add, query, and save things through it.
# Base is the parent class for all your database tables. Each table we define later will inherit from it.