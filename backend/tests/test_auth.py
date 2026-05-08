"""
Tests for Auth endpoints:
  POST /api/users/register
  POST /api/users/login
  POST /api/users/logout
"""

import pytest
from httpx import AsyncClient


class TestRegister:
    async def test_register_alumni_success(self, client: AsyncClient):
        resp = await client.post(
            "/api/users/register",
            json={
                "email": "user@example.com",
                "password": "password123",
                "role": "alumni",
            },
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["email"] == "user@example.com"
        assert data["role"] == "alumni"
        assert "id" in data
        assert "password_hash" not in data

    async def test_register_admin_success(self, client: AsyncClient):
        resp = await client.post(
            "/api/users/register",
            json={
                "email": "admin@example.com",
                "password": "password123",
                "role": "admin_bkk",
            },
        )
        assert resp.status_code == 201
        assert resp.json()["role"] == "admin_bkk"

    async def test_register_duplicate_email(self, client: AsyncClient):
        payload = {
            "email": "dup@example.com",
            "password": "password123",
            "role": "alumni",
        }
        await client.post("/api/users/register", json=payload)
        resp = await client.post("/api/users/register", json=payload)
        assert resp.status_code == 409
        assert "already registered" in resp.json()["detail"].lower()

    async def test_register_invalid_email(self, client: AsyncClient):
        resp = await client.post(
            "/api/users/register",
            json={
                "email": "not-an-email",
                "password": "password123",
                "role": "alumni",
            },
        )
        assert resp.status_code == 422

    async def test_register_short_password(self, client: AsyncClient):
        resp = await client.post(
            "/api/users/register",
            json={
                "email": "user@example.com",
                "password": "short",
                "role": "alumni",
            },
        )
        assert resp.status_code == 422

    async def test_register_invalid_role(self, client: AsyncClient):
        resp = await client.post(
            "/api/users/register",
            json={
                "email": "user@example.com",
                "password": "password123",
                "role": "super_admin",
            },
        )
        assert resp.status_code == 422

    async def test_register_missing_fields(self, client: AsyncClient):
        resp = await client.post(
            "/api/users/register", json={"email": "user@example.com"}
        )
        assert resp.status_code == 422


class TestLogin:
    async def test_login_success(self, client: AsyncClient):
        await client.post(
            "/api/users/register",
            json={
                "email": "login@example.com",
                "password": "password123",
                "role": "alumni",
            },
        )
        resp = await client.post(
            "/api/users/login",
            json={
                "email": "login@example.com",
                "password": "password123",
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert "user_id" in data
        assert data["role"] == "alumni"

    async def test_login_wrong_password(self, client: AsyncClient):
        await client.post(
            "/api/users/register",
            json={
                "email": "user@example.com",
                "password": "correct_password",
                "role": "alumni",
            },
        )
        resp = await client.post(
            "/api/users/login",
            json={
                "email": "user@example.com",
                "password": "wrong_password",
            },
        )
        assert resp.status_code == 401

    async def test_login_nonexistent_user(self, client: AsyncClient):
        resp = await client.post(
            "/api/users/login",
            json={
                "email": "nobody@example.com",
                "password": "password123",
            },
        )
        assert resp.status_code == 401

    async def test_login_missing_fields(self, client: AsyncClient):
        resp = await client.post("/api/users/login", json={"email": "user@example.com"})
        assert resp.status_code == 422

    async def test_token_structure(self, client: AsyncClient):
        """JWT token must be a 3-part dot-separated string."""
        await client.post(
            "/api/users/register",
            json={
                "email": "jwt@example.com",
                "password": "password123",
                "role": "alumni",
            },
        )
        resp = await client.post(
            "/api/users/login",
            json={
                "email": "jwt@example.com",
                "password": "password123",
            },
        )
        token = resp.json()["access_token"]
        parts = token.split(".")
        assert len(parts) == 3, "JWT must have 3 parts: header.payload.signature"


class TestLogout:
    async def test_logout_success(self, client: AsyncClient, alumni_token: str):
        resp = await client.post(
            "/api/users/logout",
            headers={"Authorization": f"Bearer {alumni_token}"},
        )
        assert resp.status_code == 200
        assert "logged out" in resp.json()["message"].lower()

    async def test_logout_invalidates_token(
        self, client: AsyncClient, alumni_token: str
    ):
        """After logout, same token must be rejected."""
        await client.post(
            "/api/users/logout",
            headers={"Authorization": f"Bearer {alumni_token}"},
        )
        resp = await client.post(
            "/api/users/logout",
            headers={"Authorization": f"Bearer {alumni_token}"},
        )
        assert resp.status_code == 401

    async def test_logout_without_token(self, client: AsyncClient):
        resp = await client.post("/api/users/logout")
        assert resp.status_code == 401
