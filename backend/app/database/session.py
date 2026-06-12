from sqlalchemy import create_engine

from sqlalchemy.orm import (
    sessionmaker,
    declarative_base,
)

from app.core.config import settings


# =========================================================
# DATABASE ENGINE
# =========================================================

engine = create_engine(

    settings.DATABASE_URL,

    # Prevent stale SSL connections
    pool_pre_ping=True,

    # Recycle old connections
    pool_recycle=300,

    # Connection pool sizing
    pool_size=10,

    max_overflow=20,

    # Helpful during debugging
    echo=False,

    # Future SQLAlchemy behavior
    future=True,
)


# =========================================================
# SESSION FACTORY
# =========================================================

SessionLocal = sessionmaker(

    autocommit=False,

    autoflush=False,

    bind=engine,
)


# =========================================================
# BASE MODEL
# =========================================================

Base = declarative_base()


# =========================================================
# DATABASE DEPENDENCY
# =========================================================

def get_db():

    db = SessionLocal()

    try:

        yield db

    finally:

        db.close()