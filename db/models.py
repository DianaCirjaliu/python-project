from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Index, Integer, String, func
from sqlalchemy.dialects.postgresql import TSVECTOR
from sqlalchemy.orm import relationship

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

    files = relationship(
        "FileRecord", back_populates="user", cascade="all, delete-orphan"
    )


class FileRecord(Base):
    __tablename__ = "files"

    id = Column[int](Integer, primary_key=True)
    original_name = Column[str](String, nullable=False)
    random_name = Column[str](String, nullable=False, index=True)
    content_type = Column(String, nullable=False)
    size = Column(Integer, nullable=False)
    path = Column[str](String, nullable=False)
    user_id = Column[int](Integer, ForeignKey("users.id"), nullable=False, index=True)
    created_at = Column[datetime](DateTime(timezone=True), server_default=func.now())

    user = relationship("UserRecord", back_populates="files")
    content = relationship(
        "FileContentRecord",
        back_populates="file",
        uselist=False,
        cascade="all, delete-orphan",
    )

    @property
    def display_name(self):
        return f"{self.original_name} (ID: {self.id})"


class FileContentRecord(Base):
    __tablename__ = "file_content"

    id = Column[int](Integer, ForeignKey("files.id"), primary_key=True)
    # Use a GIN index in Postgres for efficient full-text search.
    # We declare the index explicitly instead of using index=True to avoid a default btree index,
    # which can hit Postgres row-size limits for large tsvectors.
    content_tsv = Column[str](TSVECTOR, nullable=False)

    __table_args__ = (
        Index(
            "ix_file_content_content_tsv",
            "content_tsv",
            postgresql_using="gin",
        ),
    )

    file = relationship("FileRecord", back_populates="content")
