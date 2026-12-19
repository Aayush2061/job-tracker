# SQLAlchemy models: Python classes that describe the database tables
# and their columns (e.g. Application -> "applications" table).

from sqlalchemy import JSON,String,ForeignKey,DateTime , Text
from sqlalchemy.orm import Mapped , mapped_column 
from datetime import datetime, timezone

from database import Base

class Application(Base):
    __tablename__ = "applications"

    id: Mapped[int] = mapped_column(primary_key=True) #each row's id is unique, and the database auto-increments it for you.
    company: Mapped[str] = mapped_column(String(100))
    role: Mapped[str] = mapped_column(String(100))
    status: Mapped[str] = mapped_column(String(20) , default = "applied")
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    location: Mapped[str | None] = mapped_column(String(100), default=None)
    skills: Mapped[list[str] | None] = mapped_column(JSON, default=None)

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email:Mapped[str] = mapped_column(String(255) , unique=True , index=True)
    hashed_password:Mapped[str] = mapped_column(String(255))

class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    role: Mapped[str] = mapped_column(String(10))
    content: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )



# What each part does
# from database import Base imports the parent class you made in Step 10. Inheriting from it is what tells SQLAlchemy "this class is a table".
# __tablename__ = "applications" is the name of the table inside the database.
# id: Mapped[int] = mapped_column(primary_key=True) creates the id column. primary_key=True means each row's id is unique, and the database auto-increments it for you. This replaces your whole next_id and global code.
# Mapped[int] is the type hint (the column holds integers), and mapped_column(...) configures the column.
# String(100) is text with a maximum length of 100 characters.
# default="applied" is used if no status is given when saving a row.