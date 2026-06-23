from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.cursor import decode_cursor, encode_cursor
from app.db import close_pool, get_conn, open_pool
from app.models import ProductPage

app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup() -> None:
    open_pool()


@app.on_event("shutdown")
def shutdown() -> None:
    close_pool()


def page_limit(limit: Annotated[int | None, Query(ge=1)] = None) -> int:
    requested = limit or settings.page_size_default
    return min(requested, settings.page_size_max)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/categories")
def categories() -> dict[str, list[str]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT DISTINCT category FROM products ORDER BY category"
        ).fetchall()
    return {"categories": [row["category"] for row in rows]}


@app.get("/products", response_model=ProductPage)
def products(
    category: Annotated[str | None, Query(min_length=1, max_length=80)] = None,
    cursor: str | None = None,
    limit: int = Depends(page_limit),
) -> ProductPage:
    cursor_state = decode_cursor(cursor) if cursor else None
    if cursor_state and cursor_state["category"] != category:
        raise HTTPException(
            status_code=400,
            detail="Cursor was created for a different category filter",
        )

    with get_conn() as conn:
        if cursor_state is None:
            anchor = _load_anchor(conn, category)
            if anchor is None:
                return ProductPage(items=[], next_cursor=None)

            cursor_state = {
                "anchor_created_at": anchor["created_at"],
                "anchor_id": anchor["id"],
                "last_created_at": None,
                "last_id": None,
                "category": category,
            }

        rows = _load_page(conn, cursor_state, category, limit)

    next_cursor = None
    if len(rows) == limit:
        last = rows[-1]
        next_cursor = encode_cursor(
            anchor_created_at=cursor_state["anchor_created_at"],
            anchor_id=cursor_state["anchor_id"],
            last_created_at=last["created_at"],
            last_id=last["id"],
            category=category,
        )

    return ProductPage(items=rows, next_cursor=next_cursor)


def _load_anchor(conn, category: str | None):
    params: dict[str, object] = {}
    where = ""
    if category:
        where = "WHERE category = %(category)s"
        params["category"] = category

    return conn.execute(
        f"""
        SELECT created_at, id
        FROM products
        {where}
        ORDER BY created_at DESC, id DESC
        LIMIT 1
        """,
        params,
    ).fetchone()


def _load_page(conn, state: dict, category: str | None, limit: int):
    where = ["(created_at, id) <= (%(anchor_created_at)s, %(anchor_id)s)"]
    params = {
        "anchor_created_at": state["anchor_created_at"],
        "anchor_id": state["anchor_id"],
        "limit": limit,
    }

    if category:
        where.append("category = %(category)s")
        params["category"] = category

    if state["last_created_at"] and state["last_id"]:
        where.append("(created_at, id) < (%(last_created_at)s, %(last_id)s)")
        params["last_created_at"] = state["last_created_at"]
        params["last_id"] = state["last_id"]

    return conn.execute(
        f"""
        SELECT id, name, category, price, created_at, updated_at
        FROM products
        WHERE {" AND ".join(where)}
        ORDER BY created_at DESC, id DESC
        LIMIT %(limit)s
        """,
        params,
    ).fetchall()


app.mount("/", StaticFiles(directory="static", html=True), name="static")
