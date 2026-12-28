from tests.conftest import sample_issue


def _create(client):
    response = client.post("/api/issues", json=sample_issue())
    assert response.status_code == 201
    return response.json()["id"]


def test_valid_workflow_open_to_in_progress_to_resolved(client):
    issue_id = _create(client)

    started = client.post(f"/api/issues/{issue_id}/status", json={"status": "in_progress"})
    assert started.status_code == 200
    assert started.json()["status"] == "in_progress"
    assert started.json()["resolved_at"] is None

    resolved = client.post(
        f"/api/issues/{issue_id}/status",
        json={
            "status": "resolved",
            "resolution_notes": "Restarted the card machine and ran a test payment.",
        },
    )
    assert resolved.status_code == 200
    body = resolved.json()
    assert body["status"] == "resolved"
    assert body["resolved_at"]
    assert body["resolution_notes"].startswith("Restarted the card machine")
    assert body["time_to_close_minutes"] is not None
    assert body["time_to_close_display"]


def test_reopen_resolved_issue_with_note(client):
    issue_id = _create(client)
    client.post(f"/api/issues/{issue_id}/status", json={"status": "in_progress"})
    client.post(
        f"/api/issues/{issue_id}/status",
        json={"status": "resolved", "resolution_notes": "Cleared the paper path and printed a test receipt."},
    )

    reopened = client.post(
        f"/api/issues/{issue_id}/status",
        json={"status": "open", "reopen_note": "The printer jammed again after the lunch rush."},
    )
    assert reopened.status_code == 200
    body = reopened.json()
    assert body["status"] == "open"
    assert body["resolved_at"] is None
    assert body["time_to_close_minutes"] is None
    assert "lunch rush" in body["reopen_note"]

    detail = client.get(f"/issues/{issue_id}")
    assert "Previous resolution notes" in detail.text
    assert "Last reopen note" in detail.text


def test_cannot_skip_from_open_to_resolved(client):
    issue_id = _create(client)
    response = client.post(
        f"/api/issues/{issue_id}/status",
        json={"status": "resolved", "resolution_notes": "Tried to close it without starting work."},
    )
    assert response.status_code == 400
    assert "Cannot move from Open to Resolved" in response.json()["detail"]
    assert "In progress" in response.json()["detail"]

    still_open = client.get(f"/api/issues/{issue_id}")
    assert still_open.json()["status"] == "open"


def test_cannot_jump_to_invalid_status(client):
    issue_id = _create(client)
    response = client.post(f"/api/issues/{issue_id}/status", json={"status": "closed"})
    assert response.status_code == 400
    detail = response.json()["detail"]
    assert "not a valid status" in detail
    assert "In progress" in detail


def test_cannot_move_resolved_straight_to_in_progress(client):
    issue_id = _create(client)
    client.post(f"/api/issues/{issue_id}/status", json={"status": "in_progress"})
    client.post(
        f"/api/issues/{issue_id}/status",
        json={"status": "resolved", "resolution_notes": "Rebooted the router and checked staff Wi-Fi."},
    )

    response = client.post(f"/api/issues/{issue_id}/status", json={"status": "in_progress"})
    assert response.status_code == 400
    assert "Cannot move from Resolved to In progress" in response.json()["detail"]
    assert "reopen" in response.json()["detail"].lower()


def test_cannot_move_in_progress_back_to_open(client):
    issue_id = _create(client)
    client.post(f"/api/issues/{issue_id}/status", json={"status": "in_progress"})
    response = client.post(
        f"/api/issues/{issue_id}/status",
        json={"status": "open", "reopen_note": "Trying to send it backwards."},
    )
    assert response.status_code == 400
    assert "Cannot move from In progress to Open" in response.json()["detail"]


def test_resolving_requires_notes(client):
    issue_id = _create(client)
    client.post(f"/api/issues/{issue_id}/status", json={"status": "in_progress"})
    response = client.post(f"/api/issues/{issue_id}/status", json={"status": "resolved"})
    assert response.status_code == 400
    assert "Resolution notes is required" in response.json()["detail"]


def test_reopen_requires_note(client):
    issue_id = _create(client)
    client.post(f"/api/issues/{issue_id}/status", json={"status": "in_progress"})
    client.post(
        f"/api/issues/{issue_id}/status",
        json={"status": "resolved", "resolution_notes": "Replaced the till roll and closed the drawer."},
    )
    response = client.post(f"/api/issues/{issue_id}/status", json={"status": "open"})
    assert response.status_code == 400
    assert "reopen note" in response.json()["detail"].lower()


def test_html_status_buttons_follow_workflow(client):
    issue_id = _create(client)

    start = client.post(
        f"/issues/{issue_id}/status",
        data={"status": "in_progress"},
        follow_redirects=False,
    )
    assert start.status_code == 303

    skip = client.post(
        f"/issues/{issue_id}/status",
        data={"status": "open"},
    )
    assert skip.status_code == 400
    assert "Cannot move from In progress to Open" in skip.text

    resolved = client.post(
        f"/issues/{issue_id}/status",
        data={
            "status": "resolved",
            "resolution_notes": "Restarted the machine and took a test payment.",
        },
        follow_redirects=True,
    )
    assert resolved.status_code == 200
    assert "Resolved" in resolved.text
    assert "Time to close" in resolved.text
