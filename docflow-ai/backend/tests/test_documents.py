import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_document(client: AsyncClient, auth_headers):
    response = await client.post(
        "/api/v1/documents/",
        json={
            "title": "Test Invoice",
            "raw_content": "Invoice #1001\nVendor: Acme Corp\nTotal: $5,000",
            "file_type": "txt",
        },
        headers=auth_headers,
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Invoice"
    assert data["status"] == "pending"
    assert data["file_type"] == "txt"


@pytest.mark.asyncio
async def test_list_documents(client: AsyncClient, auth_headers):
    await client.post(
        "/api/v1/documents/",
        json={"title": "Doc 1", "raw_content": "Content 1"},
        headers=auth_headers,
    )
    await client.post(
        "/api/v1/documents/",
        json={"title": "Doc 2", "raw_content": "Content 2"},
        headers=auth_headers,
    )

    response = await client.get("/api/v1/documents/", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 2
    assert len(data["documents"]) >= 2


@pytest.mark.asyncio
async def test_get_document(client: AsyncClient, auth_headers):
    create_resp = await client.post(
        "/api/v1/documents/",
        json={"title": "Specific Doc", "raw_content": "Some content"},
        headers=auth_headers,
    )
    doc_id = create_resp.json()["id"]

    response = await client.get(f"/api/v1/documents/{doc_id}", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["title"] == "Specific Doc"


@pytest.mark.asyncio
async def test_update_document(client: AsyncClient, auth_headers):
    create_resp = await client.post(
        "/api/v1/documents/",
        json={"title": "Update Me", "raw_content": "Content"},
        headers=auth_headers,
    )
    doc_id = create_resp.json()["id"]

    response = await client.patch(
        f"/api/v1/documents/{doc_id}",
        json={"category": "invoice", "priority": "high"},
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["category"] == "invoice"
    assert response.json()["priority"] == "high"


@pytest.mark.asyncio
async def test_create_document_no_auth(client: AsyncClient):
    response = await client.post(
        "/api/v1/documents/",
        json={"title": "No Auth", "raw_content": "Content"},
    )
    assert response.status_code == 403
