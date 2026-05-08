"""
Seed job_vacancies table from jobstreet_dataset.csv.
Run: python seed_jobs.py
"""

import asyncio
import csv
import logging
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# Allow running from backend/ directory
sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://job_recommender_user:yourAppPassword123@localhost:5432/job_recommender",
)
CSV_PATH = Path(__file__).parent / "jobstreet_dataset.csv"
BATCH_SIZE = 500


def parse_float(value: str) -> float | None:
    try:
        v = float(value)
        return v if v > 0 else None
    except (ValueError, TypeError):
        return None


def clean_text(value: str) -> str | None:
    v = value.strip() if value else None
    return v if v else None


async def seed():
    from app.core.database import Base
    from app.models.models import JobVacancy

    engine = create_async_engine(DATABASE_URL, echo=False)
    SessionLocal = async_sessionmaker(bind=engine, expire_on_commit=False)

    # Create tables if not exist
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    if not CSV_PATH.exists():
        logger.error(f"CSV not found at {CSV_PATH}")
        return

    total_inserted = 0
    total_skipped = 0
    batch = []

    async with SessionLocal() as session:
        logger.info(f"Reading {CSV_PATH} ...")

        with open(CSV_PATH, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row_num, row in enumerate(reader, start=1):
                source_id = clean_text(row.get("id", ""))
                title = clean_text(row.get("jobTitle", ""))
                company = clean_text(row.get("companyName", ""))

                # Skip rows without required fields
                if not title or not company:
                    total_skipped += 1
                    continue

                job = JobVacancy(
                    source_id=source_id,
                    title=title,
                    company=company,
                    location=clean_text(row.get("locations", "")),
                    salary_min=parse_float(row.get("salaryMin", "")),
                    salary_max=parse_float(row.get("salaryMax", "")),
                    description=clean_text(row.get("description", "")),
                    employment_type=clean_text(row.get("employment", "")),
                    category=clean_text(row.get("categoriesName", "")),
                    # Use categoriesName as skills_required proxy (best available data)
                    skills_required=clean_text(row.get("categoriesName", "")),
                    is_active=True,
                )
                batch.append(job)

                if len(batch) >= BATCH_SIZE:
                    session.add_all(batch)
                    await session.commit()
                    total_inserted += len(batch)
                    logger.info(f"Inserted {total_inserted} rows so far...")
                    batch = []

            # Insert remaining batch
            if batch:
                session.add_all(batch)
                await session.commit()
                total_inserted += len(batch)

    await engine.dispose()
    logger.info(
        f"Seeding complete. Inserted: {total_inserted}, Skipped: {total_skipped}"
    )


if __name__ == "__main__":
    asyncio.run(seed())
