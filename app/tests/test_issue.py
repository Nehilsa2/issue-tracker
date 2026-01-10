def test_create_issue_missing_title():
    payload = {
        "description": "Missing title"
    }
    response = client.post("/issues/", json=payload)
    assert response.status_code == 422

def test_update_nonexistent_issue():
    patch_payload = {"status": "CLOSED", "version": 1}
    response = client.patch("/issues/99999", json=patch_payload)
    assert response.status_code == 404

def test_update_issue_version_conflict():
    payload = {"title": "Version Conflict", "description": "desc"}
    create_resp = client.post("/issues/", json=payload)
    issue_id = create_resp.json()["id"]
    patch_payload = {"status": "CLOSED", "version": 999}
    response = client.patch(f"/issues/{issue_id}", json=patch_payload)
    assert response.status_code == 409

def test_update_issue_labels():
    payload = {"title": "Label Test", "description": "desc"}
    create_resp = client.post("/issues/", json=payload)
    issue_id = create_resp.json()["id"]
    version = create_resp.json()["version"]
    patch_payload = {"labels": ["bug", "urgent"], "version": version}
    patch_resp = client.patch(f"/issues/{issue_id}", json=patch_payload)
    assert patch_resp.status_code == 200
    assert set([l["name"] for l in patch_resp.json()["labels"]]) == {"bug", "urgent"}

def test_update_issue_assignee():
    payload = {"title": "Assignee Test", "description": "desc"}
    create_resp = client.post("/issues/", json=payload)
    issue_id = create_resp.json()["id"]
    version = create_resp.json()["version"]
    patch_payload = {"assignee_id": 1, "version": version}
    patch_resp = client.patch(f"/issues/{issue_id}", json=patch_payload)
    assert patch_resp.status_code == 200
    assert patch_resp.json()["assignee_id"] == 1

def test_list_issues():
    response = client.get("/issues/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_filter_issues_by_status():
    # Create issue with status CLOSED
    payload = {"title": "Filter Test", "description": "desc"}
    create_resp = client.post("/issues/", json=payload)
    issue_id = create_resp.json()["id"]
    version = create_resp.json()["version"]
    patch_payload = {"status": "CLOSED", "version": version}
    client.patch(f"/issues/{issue_id}", json=patch_payload)
    response = client.get("/issues/?status=CLOSED")
    assert response.status_code == 200
    assert any(issue["status"] == "CLOSED" for issue in response.json())
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_create_issue():
    payload = {
        "title": "Test Issue",
        "description": "Test description",
        "assignee_id": None
    }
    response = client.post("/issues/", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Test Issue"
    assert data["description"] == "Test description"
    assert data["status"] == "OPEN"
    assert "id" in data


def test_patch_update_issue():
    # Create issue first
    payload = {
        "title": "Patch Issue",
        "description": "Patch desc",
        "assignee_id": None
    }
    create_resp = client.post("/issues/", json=payload)
    issue_id = create_resp.json()["id"]
    version = create_resp.json()["version"]
    patch_payload = {
        "status": "CLOSED",
        "version": version
    }
    patch_resp = client.patch(f"/issues/{issue_id}", json=patch_payload)
    assert patch_resp.status_code == 200
    assert patch_resp.json()["status"] == "CLOSED"
    assert patch_resp.json()["resolved_at"] is not None


def test_bulk_status_update():
    # Create two issues
    ids = []
    for i in range(2):
        resp = client.post("/issues/", json={"title": f"Bulk {i}", "description": "desc"})
        ids.append(resp.json()["id"])
    payload = {
        "issue_ids": ids,
        "status": "CLOSED"
    }
    bulk_resp = client.post("/issues/bulk-status", json=payload)
    assert bulk_resp.status_code == 200
    assert "Bulk update successful" in bulk_resp.text


def test_issue_timeline():
    # Create and update issue
    resp = client.post("/issues/", json={"title": "Timeline", "description": "desc"})
    issue_id = resp.json()["id"]
    version = resp.json()["version"]
    patch_payload = {"status": "CLOSED", "version": version}
    client.patch(f"/issues/{issue_id}", json=patch_payload)
    timeline_resp = client.get(f"/issues/{issue_id}/timeline")
    assert timeline_resp.status_code == 200
    timeline = timeline_resp.json()
    assert any(e["field"] == "status" for e in timeline)
