"""
Tests for Job Management endpoints:
  GET  /api/jobs
  GET  /api/jobs/{job_id}
  POST /api/jobs
  PUT  /api/jobs/{job_id}
  DELETE /api/jobs/{job_id}
"""

import pytest
from httpx import AsyncClient

JOB_PAYLOAD = {
    "title": "Software Engineer",
    "company": "Startup ABC",
    "skills_required": "Python Django PostgreSQL",
    "location": "Jakarta",
    "salary_min": 8000000,
    "salary_max": 15000000,
    "description": "We need a great engineer.",
    "employment_type": "full_time",
    "category": "Software Engineering",
}


class TestListJobs:
    async def test_list_jobs_authenticated(
        self, client: AsyncClient, alumni_token: str, sample_jobs: list
    ):
        resp = await client.get(
            "/api/jobs",
            headers={"Authorization": f"Bearer {alumni_token}"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "total" in data
        assert "data" in data
        assert "limit" in data
        assert "offset" in data
        assert data["total"] == len(sample_jobs)

    async def test_list_jobs_unauthenticated(self, client: AsyncClient):
        resp = await client.get("/api/jobs")
        assert resp.status_code == 401

    async def test_pagination_limit(
        self, client: AsyncClient, alumni_token: str, sample_jobs: list
    ):
        resp = await client.get(
            "/api/jobs?limit=2&offset=0",
            headers={"Authorization": f"Bearer {alumni_token}"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert len(data["data"]) == 2
        assert data["limit"] == 2
        assert data["offset"] == 0

    async def test_pagination_offset(
        self, client: AsyncClient, alumni_token: str, sample_jobs: list
    ):
        resp_page1 = await client.get(
            "/api/jobs?limit=2&offset=0",
            headers={"Authorization": f"Bearer {alumni_token}"},
        )
        resp_page2 = await client.get(
            "/api/jobs?limit=2&offset=2",
            headers={"Authorization": f"Bearer {alumni_token}"},
        )
        ids_p1 = {j["id"] for j in resp_page1.json()["data"]}
        ids_p2 = {j["id"] for j in resp_page2.json()["data"]}
        assert ids_p1.isdisjoint(ids_p2), "Pages must not overlap"

    async def test_search_by_title(
        self, client: AsyncClient, alumni_token: str, sample_jobs: list
    ):
        resp = await client.get(
            "/api/jobs?search=Python",
            headers={"Authorization": f"Bearer {alumni_token}"},
        )
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert all("python" in j["title"].lower() for j in data)

    async def test_search_no_results(
        self, client: AsyncClient, alumni_token: str, sample_jobs: list
    ):
        resp = await client.get(
            "/api/jobs?search=xyznonexistentjob",
            headers={"Authorization": f"Bearer {alumni_token}"},
        )
        assert resp.status_code == 200
        assert resp.json()["total"] == 0

    async def test_empty_db_returns_zero(self, client: AsyncClient, alumni_token: str):
        # No sample_jobs fixture used — DB is clean
        resp = await client.get(
            "/api/jobs",
            headers={"Authorization": f"Bearer {alumni_token}"},
        )
        assert resp.status_code == 200
        assert resp.json()["total"] == 0

    async def test_pagination_limit_max(self, client: AsyncClient, alumni_token: str):
        resp = await client.get(
            "/api/jobs?limit=101",
            headers={"Authorization": f"Bearer {alumni_token}"},
        )
        assert resp.status_code == 422


class TestGetJobById:
    async def test_get_existing_job(
        self, client: AsyncClient, alumni_token: str, sample_jobs: list
    ):
        job_id = sample_jobs[0]["id"]
        resp = await client.get(
            f"/api/jobs/{job_id}",
            headers={"Authorization": f"Bearer {alumni_token}"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["id"] == job_id
        assert "title" in data
        assert "company" in data

    async def test_get_nonexistent_job(self, client: AsyncClient, alumni_token: str):
        resp = await client.get(
            "/api/jobs/999999",
            headers={"Authorization": f"Bearer {alumni_token}"},
        )
        assert resp.status_code == 404

    async def test_get_job_unauthenticated(
        self, client: AsyncClient, sample_jobs: list
    ):
        job_id = sample_jobs[0]["id"]
        resp = await client.get(f"/api/jobs/{job_id}")
        assert resp.status_code == 401


class TestCreateJob:
    async def test_admin_creates_job(self, client: AsyncClient, admin_token: str):
        resp = await client.post(
            "/api/jobs",
            json=JOB_PAYLOAD,
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["title"] == JOB_PAYLOAD["title"]
        assert data["company"] == JOB_PAYLOAD["company"]
        assert data["is_active"] is True
        assert "id" in data

    async def test_alumni_cannot_create_job(
        self, client: AsyncClient, alumni_token: str
    ):
        resp = await client.post(
            "/api/jobs",
            json=JOB_PAYLOAD,
            headers={"Authorization": f"Bearer {alumni_token}"},
        )
        assert resp.status_code == 403

    async def test_create_job_unauthenticated(self, client: AsyncClient):
        resp = await client.post("/api/jobs", json=JOB_PAYLOAD)
        assert resp.status_code == 401

    async def test_create_job_missing_required_fields(
        self, client: AsyncClient, admin_token: str
    ):
        resp = await client.post(
            "/api/jobs",
            json={"title": "Incomplete Job"},  # missing 'company'
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert resp.status_code == 422

    async def test_create_job_invalid_salary_range(
        self, client: AsyncClient, admin_token: str
    ):
        resp = await client.post(
            "/api/jobs",
            json={**JOB_PAYLOAD, "salary_min": 20000000, "salary_max": 5000000},
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert resp.status_code == 422

    async def test_create_job_response_schema(
        self, client: AsyncClient, admin_token: str
    ):
        """All required fields must be in response."""
        resp = await client.post(
            "/api/jobs",
            json=JOB_PAYLOAD,
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        data = resp.json()
        for field in [
            "id",
            "title",
            "company",
            "is_active",
            "skills_required",
            "location",
        ]:
            assert field in data, f"Missing field: {field}"


class TestUpdateJob:
    async def test_admin_updates_job(
        self, client: AsyncClient, admin_token: str, sample_jobs: list
    ):
        job_id = sample_jobs[0]["id"]
        resp = await client.put(
            f"/api/jobs/{job_id}",
            json={"title": "Senior Python Engineer", "salary_min": 20000000},
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["title"] == "Senior Python Engineer"

    async def test_alumni_cannot_update_job(
        self, client: AsyncClient, alumni_token: str, sample_jobs: list
    ):
        job_id = sample_jobs[0]["id"]
        resp = await client.put(
            f"/api/jobs/{job_id}",
            json={"title": "Hacked Title"},
            headers={"Authorization": f"Bearer {alumni_token}"},
        )
        assert resp.status_code == 403

    async def test_update_nonexistent_job(self, client: AsyncClient, admin_token: str):
        resp = await client.put(
            "/api/jobs/999999",
            json={"title": "Ghost Job"},
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert resp.status_code == 404

    async def test_partial_update_preserves_other_fields(
        self, client: AsyncClient, admin_token: str, sample_jobs: list
    ):
        job_id = sample_jobs[0]["id"]
        original = sample_jobs[0]
        resp = await client.put(
            f"/api/jobs/{job_id}",
            json={"title": "Only Title Changed"},
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        data = resp.json()
        assert data["title"] == "Only Title Changed"
        assert data["company"] == original["company"]
        assert data["location"] == original["location"]


class TestDeleteJob:
    async def test_admin_deletes_job(
        self,
        client: AsyncClient,
        admin_token: str,
        alumni_token: str,
        sample_jobs: list,
    ):
        job_id = sample_jobs[0]["id"]
        resp = await client.delete(
            f"/api/jobs/{job_id}",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert resp.status_code == 200
        assert "deactivated" in resp.json()["message"].lower()

    async def test_deleted_job_not_in_list(
        self,
        client: AsyncClient,
        admin_token: str,
        alumni_token: str,
        sample_jobs: list,
    ):
        job_id = sample_jobs[0]["id"]
        await client.delete(
            f"/api/jobs/{job_id}",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        resp = await client.get(
            "/api/jobs",
            headers={"Authorization": f"Bearer {alumni_token}"},
        )
        job_ids = [j["id"] for j in resp.json()["data"]]
        assert job_id not in job_ids, "Deleted job must not appear in listing"

    async def test_alumni_cannot_delete_job(
        self, client: AsyncClient, alumni_token: str, sample_jobs: list
    ):
        job_id = sample_jobs[0]["id"]
        resp = await client.delete(
            f"/api/jobs/{job_id}",
            headers={"Authorization": f"Bearer {alumni_token}"},
        )
        assert resp.status_code == 403

    async def test_delete_nonexistent_job(self, client: AsyncClient, admin_token: str):
        resp = await client.delete(
            "/api/jobs/999999",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert resp.status_code == 404
