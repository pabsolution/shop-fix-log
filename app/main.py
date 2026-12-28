"""Shop Fix Log web app and JSON API."""

from __future__ import annotations

import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Form, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from app.articles import get_article, list_articles
from app.constants import (
    CATEGORIES,
    CATEGORY_LABELS,
    PRIORITIES,
    PRIORITY_LABELS,
    STATUS_LABELS,
    STATUSES,
)
from app.database import (
    change_status,
    create_issue,
    get_issue,
    init_db,
    list_issues,
    summary_metrics,
)
from app.seed import seed_if_empty
from app.timeutil import format_timestamp
from app.validation import ValidationError, validate_issue_payload
from app.workflow import WorkflowError, allowed_next_statuses

BASE_DIR = Path(__file__).resolve().parent
TEMPLATES = Jinja2Templates(directory=str(BASE_DIR / "templates"))
TEMPLATES.env.filters["when"] = format_timestamp
TEMPLATES.env.globals.update(
    category_labels=CATEGORY_LABELS,
    priority_labels=PRIORITY_LABELS,
    status_labels=STATUS_LABELS,
    categories=CATEGORIES,
    priorities=PRIORITIES,
    statuses=STATUSES,
)


class IssueCreate(BaseModel):
    title: str = Field(..., examples=["Card machine frozen"])
    category: str = Field(..., examples=["card_machine"])
    priority: str = Field(..., examples=["high"])
    reporter_name: str = Field(..., examples=["Maya Chen"])
    description: str = Field(..., examples=["The card machine froze during a contactless payment."])


class StatusChange(BaseModel):
    status: str = Field(..., examples=["in_progress"])
    resolution_notes: str | None = None
    reopen_note: str | None = None
    note: str | None = None


def _db_path() -> str:
    return os.environ.get("SHOP_FIX_LOG_DB", "data/shop_fix_log.db")


def _should_seed() -> bool:
    return os.environ.get("SHOP_FIX_LOG_SEED", "1") != "0"


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db(_db_path())
    if _should_seed():
        seed_if_empty(_db_path())
    yield


def create_app() -> FastAPI:
    application = FastAPI(
        title="Shop Fix Log",
        description="A lightweight fault tracker for a shop or café.",
        version="1.0.0",
        lifespan=lifespan,
    )
    application.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

    def render(request: Request, name: str, context: dict[str, Any], status_code: int = 200) -> HTMLResponse:
        payload = {"request": request, **context}
        return TEMPLATES.TemplateResponse(request, name, payload, status_code=status_code)

    def public_issue(issue: dict[str, Any]) -> dict[str, Any]:
        data = {key: value for key, value in issue.items() if key != "events"}
        if "events" in issue:
            data["events"] = issue["events"]
        return data

    @application.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "shop-fix-log"}

    @application.get("/", response_class=HTMLResponse)
    def board(
        request: Request,
        status: str | None = Query(default=None),
        category: str | None = Query(default=None),
    ) -> HTMLResponse:
        error = None
        try:
            issues = list_issues(status=status or None, category=category or None, db_path=_db_path())
        except ValueError as exc:
            issues = list_issues(db_path=_db_path())
            error = str(exc)
            status = None
            category = None
        grouped = {key: [] for key in STATUSES}
        for issue in issues:
            grouped[issue["status"]].append(issue)
        return render(
            request,
            "board.html",
            {
                "issues": issues,
                "grouped": grouped,
                "summary": summary_metrics(_db_path()),
                "filter_status": status or "",
                "filter_category": category or "",
                "error": error,
                "page": "board",
            },
        )

    @application.get("/issues/new", response_class=HTMLResponse)
    def new_issue_form(request: Request) -> HTMLResponse:
        return render(
            request,
            "new_issue.html",
            {"errors": {}, "form": {}, "page": "report"},
        )

    @application.post("/issues/new", response_class=HTMLResponse)
    async def create_issue_form(
        request: Request,
        title: str = Form(""),
        category: str = Form(""),
        priority: str = Form(""),
        reporter_name: str = Form(""),
        description: str = Form(""),
    ):
        form = {
            "title": title,
            "category": category,
            "priority": priority,
            "reporter_name": reporter_name,
            "description": description,
        }
        try:
            payload = validate_issue_payload(form)
        except ValidationError as exc:
            return render(
                request,
                "new_issue.html",
                {"errors": exc.errors, "form": form, "page": "report"},
                status_code=400,
            )
        issue = create_issue(payload, db_path=_db_path())
        return RedirectResponse(url=f"/issues/{issue['id']}", status_code=303)

    @application.get("/issues/{issue_id}", response_class=HTMLResponse)
    def issue_detail(request: Request, issue_id: int) -> HTMLResponse:
        issue = get_issue(issue_id, db_path=_db_path())
        if issue is None:
            return render(
                request,
                "not_found.html",
                {"message": "That fault could not be found.", "page": "board"},
                status_code=404,
            )
        return render(
            request,
            "issue_detail.html",
            {
                "issue": issue,
                "next_statuses": allowed_next_statuses(issue["status"]),
                "error": None,
                "page": "board",
            },
        )

    @application.post("/issues/{issue_id}/status", response_class=HTMLResponse)
    async def change_issue_status_form(
        request: Request,
        issue_id: int,
        status: str = Form(""),
        resolution_notes: str = Form(""),
        reopen_note: str = Form(""),
    ):
        issue = get_issue(issue_id, db_path=_db_path())
        if issue is None:
            return render(
                request,
                "not_found.html",
                {"message": "That fault could not be found.", "page": "board"},
                status_code=404,
            )
        try:
            change_status(
                issue_id,
                status,
                resolution_notes=resolution_notes,
                reopen_note=reopen_note,
                db_path=_db_path(),
            )
        except WorkflowError as exc:
            issue = get_issue(issue_id, db_path=_db_path())
            return render(
                request,
                "issue_detail.html",
                {
                    "issue": issue,
                    "next_statuses": allowed_next_statuses(issue["status"]),
                    "error": str(exc),
                    "page": "board",
                },
                status_code=400,
            )
        return RedirectResponse(url=f"/issues/{issue_id}", status_code=303)

    @application.get("/articles", response_class=HTMLResponse)
    def articles_page(request: Request) -> HTMLResponse:
        return render(
            request,
            "articles.html",
            {"articles": list_articles(), "page": "articles"},
        )

    @application.get("/articles/{slug}", response_class=HTMLResponse)
    def article_detail(request: Request, slug: str) -> HTMLResponse:
        article = get_article(slug)
        if article is None:
            return render(
                request,
                "not_found.html",
                {"message": "That help article could not be found.", "page": "articles"},
                status_code=404,
            )
        return render(
            request,
            "article_detail.html",
            {"article": article, "page": "articles"},
        )

    @application.get("/api/issues")
    def api_list_issues(
        status: str | None = Query(default=None),
        category: str | None = Query(default=None),
    ) -> dict[str, Any]:
        try:
            issues = list_issues(status=status, category=category, db_path=_db_path())
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return {
            "issues": [public_issue(issue) for issue in issues],
            "summary": summary_metrics(_db_path()),
        }

    @application.post("/api/issues", status_code=201)
    def api_create_issue(payload: IssueCreate) -> dict[str, Any]:
        try:
            cleaned = validate_issue_payload(payload.model_dump())
        except ValidationError as exc:
            raise HTTPException(status_code=422, detail=exc.errors) from exc
        issue = create_issue(cleaned, db_path=_db_path())
        return public_issue(issue)

    @application.get("/api/issues/{issue_id}")
    def api_get_issue(issue_id: int) -> dict[str, Any]:
        issue = get_issue(issue_id, db_path=_db_path())
        if issue is None:
            raise HTTPException(status_code=404, detail="Issue not found.")
        return public_issue(issue)

    @application.post("/api/issues/{issue_id}/status")
    def api_change_status(issue_id: int, payload: StatusChange) -> dict[str, Any]:
        issue = get_issue(issue_id, db_path=_db_path())
        if issue is None:
            raise HTTPException(status_code=404, detail="Issue not found.")

        resolution_notes = payload.resolution_notes
        reopen_note = payload.reopen_note
        if payload.note:
            if payload.status == "resolved" and not resolution_notes:
                resolution_notes = payload.note
            if payload.status == "open" and not reopen_note:
                reopen_note = payload.note

        try:
            updated = change_status(
                issue_id,
                payload.status,
                resolution_notes=resolution_notes,
                reopen_note=reopen_note,
                db_path=_db_path(),
            )
        except WorkflowError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return public_issue(updated)

    @application.get("/api/articles")
    def api_articles() -> dict[str, Any]:
        return {"articles": list_articles()}

    @application.get("/api/articles/{slug}")
    def api_article(slug: str) -> dict[str, Any]:
        article = get_article(slug)
        if article is None:
            raise HTTPException(status_code=404, detail="Article not found.")
        return article

    @application.exception_handler(404)
    async def not_found_handler(request: Request, exc: HTTPException):
        if request.url.path.startswith("/api/") or request.url.path == "/health":
            detail = getattr(exc, "detail", "Not found.")
            return JSONResponse(status_code=404, content={"detail": detail})
        return render(
            request,
            "not_found.html",
            {"message": "That page could not be found.", "page": "board"},
            status_code=404,
        )

    return application


app = create_app()
