from decimal import Decimal

from pydantic import BaseModel, model_validator


class JobBase(BaseModel):
    title: str
    company: str
    location: str | None = None
    salary_min: Decimal | None = None
    salary_max: Decimal | None = None
    skills_required: str | None = None
    description: str | None = None
    employment_type: str | None = None
    category: str | None = None


class JobCreateRequest(JobBase):
    @model_validator(mode="after")
    def validate_salary_range(self) -> "JobCreateRequest":
        if self.salary_min and self.salary_max:
            if self.salary_min > self.salary_max:
                raise ValueError("salary_min cannot exceed salary_max.")
        return self


class JobUpdateRequest(BaseModel):
    title: str | None = None
    company: str | None = None
    location: str | None = None
    salary_min: Decimal | None = None
    salary_max: Decimal | None = None
    skills_required: str | None = None
    description: str | None = None
    employment_type: str | None = None
    category: str | None = None
    is_active: bool | None = None


class JobResponse(JobBase):
    id: int
    is_active: bool

    model_config = {"from_attributes": True}


class PaginatedJobResponse(BaseModel):
    total: int
    limit: int
    offset: int
    data: list[JobResponse]
