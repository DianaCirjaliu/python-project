from datetime import datetime

from sqlalchemy import (
    Column,
    DateTime,
    Integer,
    String,
    func,
)

from db.database import Base


class UserRecord(Base):
    __tablename__ = "users"

    id = Column[int](Integer, primary_key=True, index=True)
    email = Column[str](String, unique=True, nullable=False)
    name = Column[str](String, nullable=True)
    phone = Column[str](String, nullable=True)
    avatar_url = Column[str](String, nullable=True)
    password_hash = Column[str](String, nullable=True)
    github_id = Column[int](Integer, unique=True, nullable=True, index=True)
    created_at = Column[datetime](DateTime(timezone=True), server_default=func.now())
