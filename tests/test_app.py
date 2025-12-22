import pytest
from httpx import AsyncClient, ASGITransport

from src.app import app, activities


@pytest.mark.asyncio
async def test_get_activities():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.get("/activities")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, dict)
    assert "Soccer Team" in data


@pytest.mark.asyncio
async def test_signup_and_remove_participant():
    activity = "Math Olympiad"
    email = "teststudent@example.com"

    # Ensure clean state for this email
    activities[activity]["participants"] = [p for p in activities[activity]["participants"] if p != email]

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # Sign up
        resp = await ac.post(f"/activities/{activity}/signup", params={"email": email})
        assert resp.status_code == 200
        assert email in activities[activity]["participants"]

        # Signing up again returns 400
        resp2 = await ac.post(f"/activities/{activity}/signup", params={"email": email})
        assert resp2.status_code == 400

        # Remove participant
        resp3 = await ac.delete(f"/activities/{activity}/participants", params={"email": email})
        assert resp3.status_code == 200
        assert email not in activities[activity]["participants"]


@pytest.mark.asyncio
async def test_signup_nonexistent_activity():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.post("/activities/Nonexistent/signup", params={"email": "a@b.com"})
        assert resp.status_code == 404


@pytest.mark.asyncio
async def test_remove_nonexistent_participant():
    activity = "Chess Club"
    email = "not-registered@example.com"
    # Ensure not present
    activities[activity]["participants"] = [p for p in activities[activity]["participants"] if p != email]

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.delete(f"/activities/{activity}/participants", params={"email": email})
        assert resp.status_code == 404
