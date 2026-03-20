"""SQLite database setup with async SQLAlchemy."""

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from .config import DATABASE_URL

engine = create_async_engine(DATABASE_URL, echo=False)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


async def init_db():
    async with engine.begin() as conn:
        from . import models  # noqa: F401
        await conn.run_sync(Base.metadata.create_all)
    await seed_industry_evaluators()


async def seed_industry_evaluators():
    """Populate custom_evaluators table with industry defaults if empty."""
    from sqlalchemy import func, select
    from .models import CustomEvaluator
    from .services.industry_evaluators import INDUSTRY_EVALUATOR_DEFS

    async with async_session() as session:
        count_result = await session.execute(select(func.count()).select_from(CustomEvaluator))
        if count_result.scalar() > 0:
            return  # Already seeded

        for industry_id, defs in INDUSTRY_EVALUATOR_DEFS.items():
            for d in defs:
                session.add(CustomEvaluator(
                    name=f"{industry_id}:{d['name']}",
                    display_name=d["display_name"],
                    description=d["description"],
                    industry=industry_id,
                    eval_type="prompt",
                    definition={"system_prompt": d["system_prompt"]},
                ))
        await session.commit()


async def get_db():
    async with async_session() as session:
        yield session
