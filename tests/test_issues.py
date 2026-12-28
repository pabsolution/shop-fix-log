from tests.conftest import sample_issue


def test_create_issue_via_api(client):
    response = client.post("/api/issues", json=sample_issue())
    assert response.status_code == 201
    body = response.json()
    assert body["id"] == 1
    assert body["title"] == "Card machine frozen"
    assert body["category"] == "card_machine"
    assert body["priority"] == "high"
    assert body["reporter_name"] == "Maya Chen"
    assert body["status"] == "open"
    assert body["created_at"]
    assert body["updated_at"]
    assert body["resolved_at"] is None
    assert body["time_to_close_minutes"] is None


def test_create_issue_via_html_form(client):
    response = client.post("/issues/new", data=sample_issue(), follow_redirects=False)
    assert response.status_code == 303
    assert response.headers["location"] == "/issues/1"

    detail = client.get("/issues/1")
    assert detail.status_code == 200
    assert "Card machine frozen" in detail.text
    assert "Maya Chen" in detail.text


def test_list_issues_and_filters(client):
    client.post("/api/issues", json=sample_issue())
    client.post(
        "/api/issues",
        json=sample_issue(
            title="Guest Wi-Fi dropping",
            category="wifi",
            priority="medium",
            description="Window seats keep losing the guest Wi-Fi during busy periods.",
        ),
    )

    listed = client.get("/api/issues")
    assert listed.status_code == 200
    assert listed.json()["summary"]["total"] == 2

    wifi_only = client.get("/api/issues", params={"category": "wifi"})
    assert len(wifi_only.json()["issues"]) == 1
    assert wifi_only.json()["issues"][0]["category"] == "wifi"

    open_only = client.get("/api/issues", params={"status": "open"})
    assert len(open_only.json()["issues"]) == 2


def test_create_issue_rejects_missing_title(client):
    response = client.post("/api/issues", json=sample_issue(title=""))
    assert response.status_code == 422
    assert "title" in response.json()["detail"]


def test_create_issue_rejects_invalid_category(client):
    response = client.post("/api/issues", json=sample_issue(category="oven"))
    assert response.status_code == 422
    assert "category" in response.json()["detail"]


def test_create_issue_rejects_invalid_priority(client):
    response = client.post("/api/issues", json=sample_issue(priority="urgent"))
    assert response.status_code == 422
    assert "priority" in response.json()["detail"]


def test_create_issue_rejects_short_description(client):
    response = client.post("/api/issues", json=sample_issue(description="Too short"))
    assert response.status_code == 422
    assert "description" in response.json()["detail"]


def test_html_form_shows_validation_errors(client):
    response = client.post(
        "/issues/new",
        data=sample_issue(title="", category="", reporter_name=""),
    )
    assert response.status_code == 400
    assert "Please enter a short title" in response.text
    assert "Please choose a category" in response.text
    assert "Please enter your name" in response.text


def test_get_missing_issue_returns_404(client):
    api = client.get("/api/issues/99")
    assert api.status_code == 404
    html = client.get("/issues/99")
    assert html.status_code == 404
    assert "could not be found" in html.text
