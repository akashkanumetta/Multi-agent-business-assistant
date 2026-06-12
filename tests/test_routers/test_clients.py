"""
ProposalFlow AI — Client Router Tests
Tests for client CRUD endpoints.
"""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_client(client: AsyncClient):
    """Test creating a new client."""
    response = await client.post(
        "/api/v1/clients/",
        json={
            "client_name": "John Doe",
            "email": "john@acmecorp.com",
            "company": "Acme Corp",
            "phone": "+1-555-0100",
            "industry": "Technology",
            "notes": "Interested in AI solutions",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["client_name"] == "John Doe"
    assert data["email"] == "john@acmecorp.com"
    assert data["company"] == "Acme Corp"
    assert data["status"] == "lead"
    assert "id" in data
    assert "created_at" in data


@pytest.mark.asyncio
async def test_create_client_minimal(client: AsyncClient):
    """Test creating a client with only required fields."""
    response = await client.post(
        "/api/v1/clients/",
        json={
            "client_name": "Jane Smith",
            "email": "jane@startup.io",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["client_name"] == "Jane Smith"
    assert data["company"] is None


@pytest.mark.asyncio
async def test_create_client_duplicate_email(client: AsyncClient):
    """Test that duplicate emails are rejected."""
    payload = {"client_name": "Test User", "email": "dup@test.com"}
    await client.post("/api/v1/clients/", json=payload)

    response = await client.post("/api/v1/clients/", json=payload)
    assert response.status_code in (400, 409, 500)


@pytest.mark.asyncio
async def test_list_clients(client: AsyncClient):
    """Test listing clients with pagination."""
    # Create 3 clients
    for i in range(3):
        await client.post(
            "/api/v1/clients/",
            json={"client_name": f"Client {i}", "email": f"client{i}@test.com"},
        )

    response = await client.get("/api/v1/clients/")
    assert response.status_code == 200
    data = response.json()
    assert "clients" in data
    assert data["total"] >= 3


@pytest.mark.asyncio
async def test_get_client(client: AsyncClient):
    """Test getting a single client by ID."""
    # Create client
    create_resp = await client.post(
        "/api/v1/clients/",
        json={"client_name": "Fetch Me", "email": "fetch@test.com"},
    )
    client_id = create_resp.json()["id"]

    response = await client.get(f"/api/v1/clients/{client_id}")
    assert response.status_code == 200
    assert response.json()["client_name"] == "Fetch Me"


@pytest.mark.asyncio
async def test_get_client_not_found(client: AsyncClient):
    """Test 404 for non-existent client."""
    response = await client.get("/api/v1/clients/99999")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_update_client(client: AsyncClient):
    """Test updating a client's fields."""
    create_resp = await client.post(
        "/api/v1/clients/",
        json={"client_name": "Update Me", "email": "update@test.com"},
    )
    client_id = create_resp.json()["id"]

    response = await client.put(
        f"/api/v1/clients/{client_id}",
        json={"status": "active", "company": "Updated Corp"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "active"
    assert data["company"] == "Updated Corp"


@pytest.mark.asyncio
async def test_delete_client(client: AsyncClient):
    """Test deleting a client."""
    create_resp = await client.post(
        "/api/v1/clients/",
        json={"client_name": "Delete Me", "email": "delete@test.com"},
    )
    client_id = create_resp.json()["id"]

    response = await client.delete(f"/api/v1/clients/{client_id}")
    assert response.status_code == 204

    # Verify deleted
    get_resp = await client.get(f"/api/v1/clients/{client_id}")
    assert get_resp.status_code == 404
