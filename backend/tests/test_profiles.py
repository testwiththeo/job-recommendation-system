"""
Tests for Profile endpoints:
  GET /api/profiles/{user_id}
  PUT /api/profiles/{user_id}
"""

import pytest
from httpx import AsyncClient


class TestGetProfile:
    async def test_get_own_profile(self, client: AsyncClient, alumni_user: dict):
        token = alumni_user["access_token"]
        uid = alumni_user["user_id"]
        resp = await client.get(
            f"/api/profiles/{uid}",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["user_id"] == uid
        assert "skills_text" in data

    async def test_admin_can_view_any_profile(
        self, client: AsyncClient, admin_user: dict, alumni_user: dict
    ):
        admin_token = admin_user["access_token"]
        alumni_uid = alumni_user["user_id"]
        resp = await client.get(
            f"/api/profiles/{alumni_uid}",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert resp.status_code == 200
        assert resp.json()["user_id"] == alumni_uid

    async def test_alumni_cannot_view_other_profile(
        self, client: AsyncClient, admin_user: dict, alumni_user: dict
    ):
        alumni_token = alumni_user["access_token"]
        admin_uid = admin_user["user_id"]
        resp = await client.get(
            f"/api/profiles/{admin_uid}",
            headers={"Authorization": f"Bearer {alumni_token}"},
        )
        assert resp.status_code == 403

    async def test_get_profile_unauthenticated(
        self, client: AsyncClient, alumni_user: dict
    ):
        uid = alumni_user["user_id"]
        resp = await client.get(f"/api/profiles/{uid}")
        assert resp.status_code == 401

    async def test_get_nonexistent_profile(self, client: AsyncClient, admin_token: str):
        resp = await client.get(
            "/api/profiles/999999",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert resp.status_code == 404


class TestUpdateProfile:
    async def test_update_own_profile(self, client: AsyncClient, alumni_user: dict):
        token = alumni_user["access_token"]
        uid = alumni_user["user_id"]
        payload = {
            "full_name": "Budi Santoso",
            "skills_text": "Python FastAPI PostgreSQL",
            "bio": "Backend developer with 3 years experience",
            "phone": "081234567890",
        }
        resp = await client.put(
            f"/api/profiles/{uid}",
            json=payload,
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["full_name"] == "Budi Santoso"
        assert data["skills_text"] == "Python FastAPI PostgreSQL"
        assert data["bio"] == "Backend developer with 3 years experience"
        assert data["phone"] == "081234567890"
        assert data["user_id"] == uid

    async def test_partial_update_profile(self, client: AsyncClient, alumni_user: dict):
        """Only provided fields should be updated."""
        token = alumni_user["access_token"]
        uid = alumni_user["user_id"]
        # Set initial data
        await client.put(
            f"/api/profiles/{uid}",
            json={"full_name": "Original Name", "skills_text": "Python"},
            headers={"Authorization": f"Bearer {token}"},
        )
        # Update only full_name
        resp = await client.put(
            f"/api/profiles/{uid}",
            json={"full_name": "Updated Name"},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 200
        assert resp.json()["full_name"] == "Updated Name"
        assert resp.json()["skills_text"] == "Python"

    async def test_alumni_cannot_update_other_profile(
        self, client: AsyncClient, admin_user: dict, alumni_user: dict
    ):
        alumni_token = alumni_user["access_token"]
        admin_uid = admin_user["user_id"]
        resp = await client.put(
            f"/api/profiles/{admin_uid}",
            json={"full_name": "Hacked"},
            headers={"Authorization": f"Bearer {alumni_token}"},
        )
        assert resp.status_code == 403

    async def test_admin_can_update_any_profile(
        self, client: AsyncClient, admin_user: dict, alumni_user: dict
    ):
        admin_token = admin_user["access_token"]
        alumni_uid = alumni_user["user_id"]
        resp = await client.put(
            f"/api/profiles/{alumni_uid}",
            json={"full_name": "Admin Updated This"},
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert resp.status_code == 200
        assert resp.json()["full_name"] == "Admin Updated This"

    async def test_update_profile_unauthenticated(
        self, client: AsyncClient, alumni_user: dict
    ):
        uid = alumni_user["user_id"]
        resp = await client.put(f"/api/profiles/{uid}", json={"full_name": "No Auth"})
        assert resp.status_code == 401

    async def test_skills_text_persisted_for_recommendation(
        self, client: AsyncClient, alumni_user: dict
    ):
        """skills_text must be stored correctly for ML use."""
        token = alumni_user["access_token"]
        uid = alumni_user["user_id"]
        skills = "Python Machine Learning scikit-learn Deep Learning"
        resp = await client.put(
            f"/api/profiles/{uid}",
            json={"skills_text": skills},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 200
        assert resp.json()["skills_text"] == skills
