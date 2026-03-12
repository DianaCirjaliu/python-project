from contextlib import asynccontextmanager

from sqlalchemy import text

from db.database import Base, engine


@asynccontextmanager
async def lifespan(app):
    # startup
    print("\n" + "=" * 60)
    print("Starting ChatBox API")
    print("=" * 60)

    # create tables if they dont exist
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully.")

    # check database connection
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            result.fetchone()
            print("Database connection succesfull")
    except Exception as e:
        print(f"Database connection failed: {e}")

    yield

    # shutdown
    engine.dispose()
    print("ChatBox API shutdown complete")
