from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import JobVacancy
from app.schemas.job import JobCreateRequest, JobUpdateRequest


class JobService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_jobs(
        self, limit: int, offset: int, search: str | None = None
    ) -> dict:
        base_query = select(JobVacancy).where(JobVacancy.is_active == True)

        if search:
            base_query = base_query.where(JobVacancy.title.ilike(f"%{search}%"))

        count_result = await self.db.execute(
            select(func.count()).select_from(base_query.subquery())
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            base_query.order_by(JobVacancy.id.desc()).limit(limit).offset(offset)
        )
        jobs = result.scalars().all()
        return {"total": total, "limit": limit, "offset": offset, "data": jobs}

    async def get_job_by_id(self, job_id: int) -> JobVacancy:
        result = await self.db.execute(
            select(JobVacancy).where(JobVacancy.id == job_id)
        )
        job = result.scalar_one_or_none()
        if not job:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Job not found."
            )
        return job

    async def create_job(self, payload: JobCreateRequest) -> JobVacancy:
        job = JobVacancy(**payload.model_dump())
        self.db.add(job)
        await self.db.commit()
        await self.db.refresh(job)
        return job

    async def update_job(self, job_id: int, payload: JobUpdateRequest) -> JobVacancy:
        job = await self.get_job_by_id(job_id)
        update_data = payload.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(job, field, value)
        await self.db.commit()
        await self.db.refresh(job)
        return job

    async def delete_job(self, job_id: int) -> dict:
        job = await self.get_job_by_id(job_id)
        job.is_active = False
        await self.db.commit()
        return {"message": f"Job {job_id} has been deactivated."}
