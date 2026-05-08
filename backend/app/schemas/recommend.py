from pydantic import BaseModel


class RecommendRequest(BaseModel):
    skills_override: str | None = None
    top_n: int = 10


class JobScoreItem(BaseModel):
    job_id: int
    title: str
    company: str
    location: str | None = None
    category: str | None = None
    similarity_score: float


class RecommendResponse(BaseModel):
    user_id: int
    based_on_skills: str
    recommendations: list[JobScoreItem]
