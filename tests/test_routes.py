def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "shop-fix-log"}


def test_issue_board_html(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Issue board" in response.text
    assert "Report a fault" in response.text
    assert "Open" in response.text
    assert "In progress" in response.text
    assert "Resolved" in response.text


def test_report_form_html(client):
    response = client.get("/issues/new")
    assert response.status_code == 200
    assert "Report a fault" in response.text
    assert "card_machine" in response.text
    assert "printer" in response.text
    assert "wifi" in response.text
    assert "till" in response.text


def test_help_articles_html_and_api(client):
    listing = client.get("/articles")
    assert listing.status_code == 200
    assert "Restarting the Card Machine" in listing.text
    assert "Clearing a Receipt Printer Jam" in listing.text
    assert "Troubleshooting Venue Wi-Fi" in listing.text

    card = client.get("/articles/restarting-the-card-machine")
    assert card.status_code == 200
    assert "Press and hold the power button" in card.text
    assert "Log a fault" in card.text

    printer = client.get("/articles/clearing-a-receipt-printer-jam")
    assert printer.status_code == 200
    assert "do not yank it" in printer.text.lower() or "Do not yank" in printer.text or "yank" in printer.text

    wifi = client.get("/articles/troubleshooting-venue-wifi")
    assert wifi.status_code == 200
    assert "factory-reset" in wifi.text

    api = client.get("/api/articles")
    assert api.status_code == 200
    slugs = [article["slug"] for article in api.json()["articles"]]
    assert slugs == [
        "restarting-the-card-machine",
        "clearing-a-receipt-printer-jam",
        "troubleshooting-venue-wifi",
    ]

    detail = client.get("/api/articles/restarting-the-card-machine")
    assert detail.status_code == 200
    assert len(detail.json()["steps"]) >= 5


def test_missing_article_returns_404(client):
    html = client.get("/articles/not-a-real-guide")
    assert html.status_code == 404
    api = client.get("/api/articles/not-a-real-guide")
    assert api.status_code == 404


def test_seeded_board_shows_demo_faults(seeded_client):
    page = seeded_client.get("/")
    assert page.status_code == 200
    assert "Card machine freezes on contactless" in page.text
    assert "Harbour Lane Coffee" in page.text

    api = seeded_client.get("/api/issues")
    titles = [issue["title"] for issue in api.json()["issues"]]
    assert "Card machine freezes on contactless" in titles
    assert api.json()["summary"]["total"] == 8

    resolved = seeded_client.get("/api/issues", params={"status": "resolved"}).json()["issues"]
    assert resolved
    for issue in resolved:
        assert issue["time_to_close_minutes"] is not None
        assert issue["time_to_close_minutes"] < 7 * 24 * 60


def test_board_filters_by_status_and_category(seeded_client):
    open_wifi = seeded_client.get("/", params={"status": "open", "category": "wifi"})
    assert open_wifi.status_code == 200
    assert "Guest Wi-Fi drops near the window seats" in open_wifi.text
    assert "Card machine freezes on contactless" not in open_wifi.text

    api = seeded_client.get("/api/issues", params={"status": "resolved"})
    assert all(issue["status"] == "resolved" for issue in api.json()["issues"])
    assert api.json()["issues"]
