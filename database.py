from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base

postgre = "postgresql+asyncpg://postgres:yanis@localhost/expense_tracker"

engine = create_async_engine(postgre)
localsession = sessionmaker(autoflush=False, autocommit=False, class_=AsyncSession, bind=engine)
base = declarative_base()
