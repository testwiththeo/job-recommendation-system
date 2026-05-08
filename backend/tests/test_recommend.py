"""
Tests for Recommendation Engine:
  POST /api/recommend

ML logic: TF-IDF + Cosine Similarity.
User skills compared against all active job skills_required.
"""

import pytest
from httpx import AsyncClient


class TestRecommendEngine:
    async def test_recommend_returns_correct_schema(
        self, client: AsyncClient, alumni_user: dict, sample_jobs: list
    ):
        token = alumni_user["access_token"]
        uid = alumni_user["user_id"]
        # Set skills first
        await client.put(
            f"/api/profiles/{uid}",
            json={"skills_text": "Python FastAPI PostgreSQL"},
            headers={"Authorization": f"Bearer {token}"},
        )
        resp = await client.post(
            "/api/recommend",
            json={"top_n": 5},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "user_id" in data
        assert "based_on_skills" in data
        assert "recommendations" in data
        assert data["user_id"] == uid
        assert isinstance(data["recommendations"], list)

    async def test_recommend_item_schema(
        self, client: AsyncClient, alumni_user: dict, sample_jobs: list
    ):
        """Each recommendation item must contain required fields."""
        token = alumni_user["access_token"]
        uid = alumni_user["user_id"]
        await client.put(
            f"/api/profiles/{uid}",
            json={"skills_text": "Python Machine Learning scikit-learn"},
            headers={"Authorization": f"Bearer {token}"},
        )
        resp = await client.post(
            "/api/recommend",
            json={"top_n": 3},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 200
        for item in resp.json()["recommendations"]:
            assert "job_id" in item
            assert "title" in item
            assert "company" in item
            assert "similarity_score" in item
            assert 0.0 <= item["similarity_score"] <= 1.0

    async def test_recommend_python_skills_match_python_jobs(
        self, client: AsyncClient, alumni_user: dict, sample_jobs: list
    ):
        """
        User with Python skills must get Python-related jobs at top,
        NOT Frontend Developer (JavaScript only).
        """
        token = alumni_user["access_token"]
        uid = alumni_user["user_id"]
        await client.put(
            f"/api/profiles/{uid}",
            json={"skills_text": "Python FastAPI PostgreSQL REST API"},
            headers={"Authorization": f"Bearer {token}"},
        )
        resp = await client.post(
            "/api/recommend",
            json={"top_n": 4},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 200
        recs = resp.json()["recommendations"]
        assert len(recs) > 0

        top_job_ids = [r["job_id"] for r in recs]
        frontend_job_id = next(j["id"] for j in sample_jobs if "Frontend" in j["title"])
        python_backend_id = next(
            j["id"] for j in sample_jobs if "Python Backend" in j["title"]
        )

        # Python Backend Engineer must rank higher than Frontend Developer
        if frontend_job_id in top_job_ids and python_backend_id in top_job_ids:
            assert top_job_ids.index(python_backend_id) < top_job_ids.index(
                frontend_job_id
            )

    async def test_recommend_ml_skills_match_ml_jobs(
        self, client: AsyncClient, alumni_user: dict, sample_jobs: list
    ):
        """User with ML skills must get Data Scientist and ML Engineer at top."""
        token = alumni_user["access_token"]
        uid = alumni_user["user_id"]
        await client.put(
            f"/api/profiles/{uid}",
            json={
                "skills_text": "Python Machine Learning scikit-learn Deep Learning TensorFlow"
            },
            headers={"Authorization": f"Bearer {token}"},
        )
        resp = await client.post(
            "/api/recommend",
            json={"top_n": 4},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 200
        recs = resp.json()["recommendations"]
        top_titles = [r["title"] for r in recs[:2]]

        ml_titles = {"Data Scientist", "ML Engineer"}
        matched = ml_titles.intersection(set(top_titles))
        assert len(matched) >= 1, f"Expected ML jobs in top 2, got: {top_titles}"

    async def test_recommend_scores_sorted_descending(
        self, client: AsyncClient, alumni_user: dict, sample_jobs: list
    ):
        """Similarity scores must be in descending order."""
        token = alumni_user["access_token"]
        uid = alumni_user["user_id"]
        await client.put(
            f"/api/profiles/{uid}",
            json={"skills_text": "Python FastAPI scikit-learn Machine Learning"},
            headers={"Authorization": f"Bearer {token}"},
        )
        resp = await client.post(
            "/api/recommend",
            json={"top_n": 10},
            headers={"Authorization": f"Bearer {token}"},
        )
        scores = [r["similarity_score"] for r in resp.json()["recommendations"]]
        assert scores == sorted(scores, reverse=True), "Scores must be descending"

    async def test_recommend_top_n_respected(
        self, client: AsyncClient, alumni_user: dict, sample_jobs: list
    ):
        """API must return at most top_n results."""
        token = alumni_user["access_token"]
        uid = alumni_user["user_id"]
        await client.put(
            f"/api/profiles/{uid}",
            json={"skills_text": "Python Django REST"},
            headers={"Authorization": f"Bearer {token}"},
        )
        resp = await client.post(
            "/api/recommend",
            json={"top_n": 2},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 200
        assert len(resp.json()["recommendations"]) <= 2

    async def test_recommend_with_skills_override(
        self, client: AsyncClient, alumni_user: dict, sample_jobs: list
    ):
        """skills_override bypasses profile — uses provided skills directly."""
        token = alumni_user["access_token"]
        resp = await client.post(
            "/api/recommend",
            json={
                "skills_override": "JavaScript React TypeScript CSS HTML",
                "top_n": 4,
            },
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["based_on_skills"] == "JavaScript React TypeScript CSS HTML"
        recs = data["recommendations"]
        if recs:
            assert recs[0]["title"] == "Frontend Developer"

    async def test_recommend_no_skills_returns_400(
        self, client: AsyncClient, alumni_user: dict, sample_jobs: list
    ):
        """Empty profile skills (no override) must return 400."""
        token = alumni_user["access_token"]
        uid = alumni_user["user_id"]
        # Profile has no skills set (fresh from fixture)
        resp = await client.post(
            "/api/recommend",
            json={"top_n": 5},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 400
        assert "skills" in resp.json()["detail"].lower()

    async def test_recommend_unauthenticated(self, client: AsyncClient):
        resp = await client.post("/api/recommend", json={"top_n": 5})
        assert resp.status_code == 401

    async def test_recommend_no_jobs_returns_empty(
        self, client: AsyncClient, alumni_user: dict
    ):
        """When DB has no jobs, recommendations list must be empty."""
        token = alumni_user["access_token"]
        uid = alumni_user["user_id"]
        await client.put(
            f"/api/profiles/{uid}",
            json={"skills_text": "Python FastAPI"},
            headers={"Authorization": f"Bearer {token}"},
        )
        resp = await client.post(
            "/api/recommend",
            json={"top_n": 5},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 200
        assert resp.json()["recommendations"] == []

    async def test_recommend_based_on_skills_field(
        self, client: AsyncClient, alumni_user: dict, sample_jobs: list
    ):
        """based_on_skills field must match profile skills_text."""
        token = alumni_user["access_token"]
        uid = alumni_user["user_id"]
        my_skills = "Python Data Analysis Pandas"
        await client.put(
            f"/api/profiles/{uid}",
            json={"skills_text": my_skills},
            headers={"Authorization": f"Bearer {token}"},
        )
        resp = await client.post(
            "/api/recommend",
            json={"top_n": 3},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.json()["based_on_skills"] == my_skills
