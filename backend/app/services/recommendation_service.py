"""
Recommendation Service: TF-IDF + Cosine Similarity
Optimized for large datasets via sparse matrix operations.
"""

import logging
from typing import Sequence

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import JobVacancy, UserProfile
from app.schemas.recommend import JobScoreItem

logger = logging.getLogger(__name__)

TOP_N_DEFAULT = 10


class RecommendationService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def _get_user_skills(self, user_id: int) -> str:
        result = await self.db.execute(
            select(UserProfile.skills_text).where(UserProfile.user_id == user_id)
        )
        skills = result.scalar_one_or_none()
        if not skills or not skills.strip():
            raise ValueError(
                "User profile has no skills defined. Please update your profile first."
            )
        return skills.strip()

    async def _fetch_active_jobs(self) -> Sequence:
        """
        Fetch only columns needed for ML to minimize memory usage.
        """
        result = await self.db.execute(
            select(
                JobVacancy.id,
                JobVacancy.title,
                JobVacancy.company,
                JobVacancy.location,
                JobVacancy.category,
                JobVacancy.skills_required,
                JobVacancy.description,
            ).where(
                JobVacancy.is_active == True,
            )
        )
        return result.all()

    def _build_corpus_text(self, row) -> str:
        """
        Combine skills_required + category + title into a rich text for TF-IDF.
        Falls back gracefully if fields are None.
        """
        parts = [
            row.skills_required or "",
            row.category or "",
            row.title or "",
        ]
        return " ".join(p.strip() for p in parts if p.strip())

    def _compute_recommendations(
        self,
        user_skills: str,
        jobs: Sequence,
        top_n: int,
    ) -> list[JobScoreItem]:
        """
        Core ML logic using TF-IDF + cosine similarity (sparse matrix).
        """
        if not jobs:
            return []

        job_corpus = [self._build_corpus_text(row) for row in jobs]

        # Filter out jobs with no meaningful text
        valid_indices = [i for i, text in enumerate(job_corpus) if text.strip()]
        if not valid_indices:
            return []

        valid_jobs = [jobs[i] for i in valid_indices]
        valid_corpus = [job_corpus[i] for i in valid_indices]

        corpus = [user_skills] + valid_corpus

        vectorizer = TfidfVectorizer(
            analyzer="word",
            ngram_range=(1, 2),
            min_df=1,
            sublinear_tf=True,
            strip_accents="unicode",
            lowercase=True,
            max_features=50000,
        )

        tfidf_matrix = vectorizer.fit_transform(corpus)

        user_vector = tfidf_matrix[0]
        job_matrix = tfidf_matrix[1:]

        scores = cosine_similarity(user_vector, job_matrix).flatten()

        top_n = min(top_n, len(scores))
        top_indices = np.argsort(scores)[::-1][:top_n]

        recommendations = []
        for idx in top_indices:
            score = float(scores[idx])
            if score > 0.0:
                row = valid_jobs[idx]
                recommendations.append(
                    JobScoreItem(
                        job_id=row.id,
                        title=row.title,
                        company=row.company,
                        location=row.location,
                        category=row.category,
                        similarity_score=round(score, 4),
                    )
                )

        return recommendations

    async def get_recommendations(
        self,
        user_id: int,
        skills_override: str | None = None,
        top_n: int = TOP_N_DEFAULT,
    ) -> dict:
        user_skills = skills_override or await self._get_user_skills(user_id)

        logger.info(f"Fetching jobs for recommendation (user_id={user_id})")
        jobs = await self._fetch_active_jobs()
        logger.info(f"Total candidate jobs: {len(jobs)}")

        recommendations = self._compute_recommendations(user_skills, jobs, top_n)

        return {
            "user_id": user_id,
            "based_on_skills": user_skills,
            "recommendations": recommendations,
        }
