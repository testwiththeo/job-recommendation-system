from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import TokenPayload, get_current_user, require_admin
from app.schemas.job import (
    JobCreateRequest,
    JobResponse,
    JobUpdateRequest,
    PaginatedJobResponse,
)
from app.services.job_service import JobService

router = APIRouter(prefix="/jobs", tags=["Jobs"])


@router.get(
    "",
    response_model=PaginatedJobResponse,
    summary="List all active jobs with server-side pagination",
)
async def list_jobs(
    limit: int = Query(
        default=10, ge=1, le=100, description="Number of results per page"
    ),
    offset: int = Query(default=0, ge=0, description="Number of records to skip"),
    search: str | None = Query(default=None, description="Search jobs by title"),
    db: AsyncSession = Depends(get_db),
    _: TokenPayload = Depends(get_current_user),
):
    service = JobService(db)
    return await service.get_jobs(limit=limit, offset=offset, search=search)


@router.get(
    "/{job_id}",
    response_model=JobResponse,
    summary="Get a specific job by ID",
)
async def get_job(
    job_id: int,
    db: AsyncSession = Depends(get_db),
    _: TokenPayload = Depends(get_current_user),
):
    service = JobService(db)
    return await service.get_job_by_id(job_id)


@router.post(
    "",
    response_model=JobResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new job vacancy (Admin BKK only)",
)
async def create_job(
    payload: JobCreateRequest,
    db: AsyncSession = Depends(get_db),
    _: TokenPayload = Depends(require_admin),
):
    service = JobService(db)
    return await service.create_job(payload)


@router.put(
    "/{job_id}",
    response_model=JobResponse,
    summary="Update a job vacancy (Admin BKK only)",
)
async def update_job(
    job_id: int,
    payload: JobUpdateRequest,
    db: AsyncSession = Depends(get_db),
    _: TokenPayload = Depends(require_admin),
):
    service = JobService(db)
    return await service.update_job(job_id, payload)


@router.delete(
    "/{job_id}",
    summary="Soft-delete a job vacancy (Admin BKK only)",
)
async def delete_job(
    job_id: int,
    db: AsyncSession = Depends(get_db),
    _: TokenPayload = Depends(require_admin),
):
    service = JobService(db)
    return await service.delete_job(job_id)
