from __future__ import annotations

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker


def create_sql_lite_engine(path: str | None = None):
    # take address from settings file
    # if path is None:
    #     path = settings.sqlite_database_url

    # if we cant find anything stop operation
    # if not path:
    #     raise ValueError("SQLITE_DATABASE_URL enviorment variable is not set")

    return create_engine(f"sqlite:///{path}")


Base = declarative_base()

engine = create_sql_lite_engine("chatbox.db")
Session = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    if Session is None:
        raise ValueError("Database not configured.")
    db = Session()  # open a new session
    try:
        yield db  # lend session to whom its needed
    finally:
        db.close()  # always close door
